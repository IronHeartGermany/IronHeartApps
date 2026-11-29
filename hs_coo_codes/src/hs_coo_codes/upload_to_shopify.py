'''
Upload COO, HS, and country HS Codes to Shopify via the Shopify API.
'''

import csv
import logging
import os
import sys
import time

from typing import NamedTuple

import click
import requests

from .columns import InventoryColumns
from .coo_codes import COOCodes
from .country_codes import Country, get_country_codes, get_us_hts_code
from . import csv_utilities

class Codes(NamedTuple):
    """COO and HS Codes, and the HS Codes per country as (country, code) pairs sorted by country"""
    coo: str | None
    hs: str | None
    country_hs: tuple[tuple[str, str], ...]


class ItemUpdate(NamedTuple):
    """The codes to send for an inventory item, and all the codes it should have afterwards.
    Shopify keeps the country codes it is not sent, so the expected codes also include the
    stored codes of the countries that are not sent."""
    codes: Codes
    expected: Codes


API_VERSION = "2026-10"
PAGE_SIZE = 100
MAX_THROTTLE_RETRIES = 3
PROGRESS_INTERVAL = 100

VARIANTS_QUERY = """
query ($cursor: String, $pageSize: Int!) {
  productVariants(first: $pageSize, after: $cursor) {
    pageInfo { hasNextPage endCursor }
    nodes {
      sku
      inventoryItem {
        id
        countryCodeOfOrigin
        harmonizedSystemCode
        countryHarmonizedSystemCodes(first: 10) {
          pageInfo { hasNextPage }
          nodes { countryCode harmonizedSystemCode }
        }
      }
    }
  }
}
"""


UPDATE_MUTATION = """
mutation ($id: ID!, $input: InventoryItemInput!) {
  inventoryItemUpdate(id: $id, input: $input) {
    inventoryItem {
      id
      countryCodeOfOrigin
      harmonizedSystemCode
      countryHarmonizedSystemCodes(first: 250) {
        pageInfo { hasNextPage }
        nodes { countryCode harmonizedSystemCode }
      }
    }
    userErrors { field message }
  }
}
"""


@click.command()
@click.option('--input-file', required=True, type=click.Path(exists=True),
              help="Input CSV file containing COO, HS, and US-HTS Codes")
@click.option('--dry-run', is_flag=True,
              help="Show the changes that would be uploaded without uploading them")
def cli(input_file, dry_run):
    """Main function"""

    logging.basicConfig(level=logging.INFO)

    action = "Dry run" if dry_run else "Upload to Shopify"
    if upload_to_shopify(input_file, dry_run):
        logging.info("%s successful", action)
    else:
        logging.critical("%s failed", action)
        sys.exit(1)


def upload_to_shopify(input_file: str, dry_run: bool = False) -> bool:
    """Upload COO, HS, and country HS Codes to Shopify.
    With dry_run, only log the changes that would be uploaded."""
    try:
        with open(input_file, 'r', encoding='utf-8', newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
            if not csv_utilities.validate_header(header):
                logging.error("Header validation failed")
                return False
            if len(header) != len(InventoryColumns):
                logging.error("Header too short (check if US HTS is included)")
                return False

            # Get mapping from sku to codes from the CSV
            csv_sku_to_codes = _get_csv_sku_to_codes(reader, len(header))
            if csv_sku_to_codes is None:
                return False

        # Connect to the Shopify Admin API
        connection = _create_session()
        if connection is None:
            return False
        session, graphql_url = connection

        # Get mapping from sku to a list of (id, codes) from Shopify
        shopify_sku_to_items = _get_shopify_sku_to_items(session, graphql_url)
        if shopify_sku_to_items is None:
            return False

        # Create dictionary from inventory IDs to codes (used to upload codes)
        shopify_id_to_updates, problem_skus = _create_id_to_updates(csv_sku_to_codes,
                                                                    shopify_sku_to_items)

        if dry_run:
            _log_planned_changes(shopify_sku_to_items, shopify_id_to_updates)
            return len(problem_skus) == 0

        if len(problem_skus) > 0:
            return False

        # Upload codes to Shopify
        if not _upload_codes_to_shopify(session, graphql_url, shopify_id_to_updates):
            return False

    except (OSError, csv.Error, StopIteration) as e:
        logging.error("Upload to Shopify failed: %s", e)
        return False

    return True

def _get_csv_sku_to_codes(reader, row_length: int) -> dict[str, Codes] | None:
    """Get the dictionary from sku to codes from the CSV. The country HS Codes come from the
    product category, which is determined again from the SKU and title and must give the
    US HTS Code in the CSV."""
    sku_to_codes: dict[str, Codes] = {}
    num_rows_without_sku = 0
    for index, row in enumerate(reader, start=2):
        if not csv_utilities.validate_row(index, row_length, row, check_hs=True,
                                          check_coo=True, check_us_hts=True):
            logging.error("Row validation failed for row %s", index)
            return None

        sku = row[InventoryColumns.SKU.value]
        coo = row[InventoryColumns.COO.value]
        hs = row[InventoryColumns.HS_CODE.value]
        us_hts = row[InventoryColumns.US_HTS_CODE.value]

        # Validate values that will be uploaded
        if coo not in COOCodes:
            logging.error("Invalid COO Code (%s) in row %d", coo, index)
            return None
        if not (len(us_hts) == 10 and us_hts.isdigit() and us_hts.isascii()):
            logging.error("US HTS Code (%s) is not 10-digit ASCII in row %d", us_hts, index)
            return None
        if not hs == us_hts[:6]:
            logging.error("HS Code (%s) is not first 6 digits of US HTS Code (%s) in row %d",
                          hs, us_hts, index)
            return None

        if not sku:
            num_rows_without_sku += 1
            continue

        title = row[InventoryColumns.TITLE.value]
        category = csv_utilities.get_hs_from_sku_and_title(sku, title.lower())
        if category is None:
            logging.error("No product category for SKU %s (title %s) in row %d", sku, title, index)
            return None
        if get_us_hts_code(category) != us_hts:
            logging.error("US HTS Code (%s) in row %d does not match %s (%s) for SKU %s",
                          us_hts, index, category.name, get_us_hts_code(category), sku)
            return None
        codes = Codes(coo, hs, _sort_country_codes(get_country_codes(category).items()))

        if sku not in sku_to_codes:
            sku_to_codes[sku] = codes
        else:
            existing_codes = sku_to_codes[sku]
            if existing_codes.coo != coo:
                logging.error("COO (%s) does not match existing COO (%s) for SKU %s",
                              coo, existing_codes.coo, sku)
                return None
            if existing_codes.hs != hs:
                logging.error("HS (%s) does not match existing HS (%s) for SKU %s",
                              hs, existing_codes.hs, sku)
                return None
            if existing_codes.country_hs != codes.country_hs:
                logging.error("Country HS codes %s do not match existing codes %s for SKU %s",
                              codes.country_hs, existing_codes.country_hs, sku)
                return None

    if num_rows_without_sku > 0:
        logging.warning("%d rows do not have an SKU in the CSV", num_rows_without_sku)
    return sku_to_codes


def _create_session() -> tuple[requests.Session, str] | None:
    """Get an access token and return a session using it and the GraphQL URL"""
    try:
        store = os.environ["SHOPIFY_STORE"]
        response = requests.post(f"https://{store}/admin/oauth/access_token", timeout=30, data={
            "grant_type": "client_credentials",
            "client_id": os.environ["SHOPIFY_CLIENT_ID"],
            "client_secret": os.environ["SHOPIFY_CLIENT_SECRET"]})
        response.raise_for_status()
        token = response.json()["access_token"]
    except KeyError as e:
        logging.error("Environment variable or access token %s missing", e)
        return None
    except (requests.RequestException, ValueError) as e:
        logging.error("Could not get Shopify access token: %s", e)
        return None

    session = requests.Session()
    session.headers["X-Shopify-Access-Token"] = token
    return session, f"https://{store}/admin/api/{API_VERSION}/graphql.json"


def _graphql(session: requests.Session, graphql_url: str, query: str,
             variables: dict) -> dict | None:
    """Run a GraphQL query and return its data, or None on any error.
    Throttled queries are retried up to MAX_THROTTLE_RETRIES times."""
    for attempt in range(MAX_THROTTLE_RETRIES + 1):
        try:
            response = session.post(graphql_url, json={"query": query, "variables": variables},
                                    timeout=60)
            response.raise_for_status()
            result = response.json()
        except (requests.RequestException, ValueError) as e:
            logging.error("Shopify GraphQL request failed: %s", e)
            return None

        cost = result.get("extensions", {}).get("cost", {})
        throttle = cost.get("throttleStatus")

        if "errors" in result:
            throttled = all(error.get("extensions", {}).get("code") == "THROTTLED"
                            for error in result["errors"])
            if (not throttled or throttle is None or "requestedQueryCost" not in cost
                    or attempt == MAX_THROTTLE_RETRIES):
                logging.error("Shopify GraphQL errors: %s", result["errors"])
                return None
            # Wait until the budget covers the requested cost, then retry
            wait = ((cost["requestedQueryCost"] - throttle["currentlyAvailable"])
                    / throttle["restoreRate"] + 1)
            logging.warning("Shopify query throttled (needs %d, %d available), "
                            "retrying in %.1f s", cost["requestedQueryCost"],
                            throttle["currentlyAvailable"], wait)
            time.sleep(max(wait, 1))
            continue

        # Wait if the query cost budget is running low
        if throttle and throttle["currentlyAvailable"] < throttle["maximumAvailable"] / 4:
            wait = ((throttle["maximumAvailable"] / 2 - throttle["currentlyAvailable"])
                    / throttle["restoreRate"])
            logging.info("Shopify query budget low (%d available), sleeping %.1f s",
                         throttle["currentlyAvailable"], wait)
            time.sleep(wait)

        return result["data"]

    return None


def _get_shopify_sku_to_items(session: requests.Session, graphql_url: str
                              ) -> dict[str, list[tuple[str, Codes]]] | None:
    """Get a dictionary from sku to a list of (inventory_item_id, codes) from Shopify"""
    sku_to_items: dict[str, list[tuple[str, Codes]]] = {}
    num_variants_without_sku = 0
    cursor = None
    while True:
        data = _graphql(session, graphql_url, VARIANTS_QUERY,
                        {"cursor": cursor, "pageSize": PAGE_SIZE})
        if data is None:
            return None
        variants = data["productVariants"]

        for variant in variants["nodes"]:
            sku = variant["sku"]
            if not sku:
                num_variants_without_sku += 1
                continue
            item = variant["inventoryItem"]
            country_codes = item["countryHarmonizedSystemCodes"]
            if country_codes["pageInfo"]["hasNextPage"]:
                logging.error("SKU %s has too many country HS codes to read them all", sku)
                return None
            sku_to_items.setdefault(sku, []).append((item["id"], _get_item_codes(item)))

        if not variants["pageInfo"]["hasNextPage"]:
            break
        cursor = variants["pageInfo"]["endCursor"]

    if num_variants_without_sku > 0:
        logging.warning("%d variants do not have an SKU in Shopify", num_variants_without_sku)
    logging.info("Read %d SKUs from Shopify", len(sku_to_items))
    return sku_to_items


def _sort_country_codes(country_codes) -> tuple[tuple[str, str], ...]:
    """Sort (country, code) pairs by country, so that codes can be compared"""
    return tuple(sorted((str(country), code) for country, code in country_codes))


def _get_item_codes(item: dict) -> Codes:
    """Get the codes of an inventory item returned by the API"""
    country_hs = _sort_country_codes(
        (country_code["countryCode"], country_code["harmonizedSystemCode"])
        for country_code in item["countryHarmonizedSystemCodes"]["nodes"])
    return Codes(item["countryCodeOfOrigin"], item["harmonizedSystemCode"], country_hs)


def _create_id_to_updates(csv_sku_to_codes: dict[str, Codes],
                          shopify_sku_to_items: dict[str, list[tuple[str, Codes]]]
                          ) -> tuple[dict[str, ItemUpdate], list[str]]:
    """Create a dictionary from inventory item id to the update of its codes, and the list of
    SKUs that cannot be uploaded. Only the country codes in the table are changed; the codes
    stored for other countries are kept."""
    id_to_updates: dict[str, ItemUpdate] = {}
    problem_skus = []
    table_countries = {str(country) for country in Country}
    for (sku, csv_codes) in csv_sku_to_codes.items():
        if sku not in shopify_sku_to_items:
            logging.warning("SKU %s in CSV but not Shopify - cannot upload", sku)
            problem_skus.append(sku)
            continue

        sent_countries = {country for country, _ in csv_codes.country_hs}
        for (shopify_id, shopify_codes) in shopify_sku_to_items[sku]:
            kept_codes = tuple((country, code) for country, code in shopify_codes.country_hs
                               if country not in sent_countries)
            # A country of the table without a code for this category is left unchanged, but a
            # code stored for it may be left over from an earlier classification
            blank_codes = [(country, code) for country, code in kept_codes
                           if country in table_countries]
            if blank_codes:
                logging.warning("Inventory item %s (SKU %s) keeps country HS codes %s that the "
                                "table leaves blank", shopify_id, sku, blank_codes)
            expected = Codes(csv_codes.coo, csv_codes.hs,
                             _sort_country_codes(csv_codes.country_hs + kept_codes))
            if expected != shopify_codes:
                id_to_updates[shopify_id] = ItemUpdate(csv_codes, expected)

    if not id_to_updates and len(problem_skus) == 0:
        logging.info("Shopify already synced with CSV - nothing to upload")
    return id_to_updates, problem_skus


def _log_planned_changes(shopify_sku_to_items: dict[str, list[tuple[str, Codes]]],
                         id_to_updates: dict[str, ItemUpdate]) -> None:
    """Log each inventory item that would be updated, with its current and new codes"""
    for sku, items in shopify_sku_to_items.items():
        for shopify_id, shopify_codes in items:
            if shopify_id in id_to_updates:
                logging.info("Would update %s (SKU %s): %s -> %s",
                             shopify_id, sku, shopify_codes, id_to_updates[shopify_id].expected)
    logging.info("Dry run: %d inventory items would be updated", len(id_to_updates))


def _upload_codes_to_shopify(session: requests.Session, graphql_url: str,
                             id_to_updates: dict[str, ItemUpdate]) -> bool:
    """Upload the codes of each inventory item. Failed items are logged and the
    remaining items are still uploaded. Returns True if every item succeeded."""
    num_failed = 0
    for index, (shopify_id, update) in enumerate(id_to_updates.items(), start=1):
        if not _upload_item_codes(session, graphql_url, shopify_id, update):
            num_failed += 1
        if index % PROGRESS_INTERVAL == 0:
            logging.info("Processed %d of %d inventory items (%d failed)",
                         index, len(id_to_updates), num_failed)

    if num_failed > 0:
        logging.error("%d of %d inventory items failed to upload", num_failed, len(id_to_updates))
        return False
    logging.info("Uploaded codes for %d inventory items", len(id_to_updates))
    return True


def _upload_item_codes(session: requests.Session, graphql_url: str, shopify_id: str,
                       update: ItemUpdate) -> bool:
    """Upload the codes of one inventory item and check that Shopify stored them and kept the
    codes of the other countries"""
    codes = update.codes
    data = _graphql(session, graphql_url, UPDATE_MUTATION, {"id": shopify_id, "input": {
        "countryCodeOfOrigin": codes.coo,
        "harmonizedSystemCode": codes.hs,
        "countryHarmonizedSystemCodes": [{"countryCode": country, "harmonizedSystemCode": code}
                                         for country, code in codes.country_hs]}})
    if data is None:
        logging.error("Upload failed for inventory item %s", shopify_id)
        return False

    result = data["inventoryItemUpdate"]
    if result["userErrors"]:
        logging.error("Upload failed for inventory item %s: %s", shopify_id, result["userErrors"])
        return False

    # Read back what Shopify stored
    item = result["inventoryItem"]
    if item["countryHarmonizedSystemCodes"]["pageInfo"]["hasNextPage"]:
        logging.error("Inventory item %s has too many country HS codes to verify them",
                      shopify_id)
        return False
    stored_codes = _get_item_codes(item)
    if stored_codes != update.expected:
        logging.error("Inventory item %s stored %s instead of %s", shopify_id, stored_codes,
                      update.expected)
        return False

    return True


if __name__ == "__main__":
    cli.main()
