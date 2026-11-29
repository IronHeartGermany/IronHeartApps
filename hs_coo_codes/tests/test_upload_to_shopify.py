"""
Test uploading codes to Shopify. The Shopify API is mocked, so no requests reach the store.
"""

import csv
import logging

import pytest
import requests
from click.testing import CliRunner

from hs_coo_codes import create_codes, upload_to_shopify
from hs_coo_codes.columns import header_map, InventoryColumns
from hs_coo_codes.country_codes import get_country_codes, get_us_hts_code
from hs_coo_codes.hs_codes import ProductCategory
from hs_coo_codes.upload_to_shopify import Codes, ItemUpdate

GRAPHQL_URL = "https://test-store.myshopify.com/admin/api/2026-10/graphql.json"
HEADER = [header_map[column][0] for column in InventoryColumns]
TITLES = {"IHT-1610-WHT": "IHT-1610-WHT - 6.5oz Loopwheel Crew Neck T-Shirt (Short)- White",
          "IH-634S": "IH-634S - 21oz Selvedge Denim Straight Cut Jeans - Indigo"}


def category_codes(coo: str, category: ProductCategory) -> Codes:
    """The codes to upload for a product category"""
    return Codes(coo, get_us_hts_code(category)[:6],
                 tuple(sorted((str(country), code)
                              for country, code in get_country_codes(category).items())))


TSHIRT_CODES = category_codes("JP", ProductCategory.COTTON_T_SHIRT)
JEANS_CODES = category_codes("JP", ProductCategory.JEANS_BLUE_DENIM)
TSHIRT_UPDATE = ItemUpdate(TSHIRT_CODES, TSHIRT_CODES)
JEANS_UPDATE = ItemUpdate(JEANS_CODES, JEANS_CODES)


def make_row(sku: str, coo: str, hs: str, us_hts: str) -> list[str]:
    """Create a valid CSV row with the given SKU and codes, and the real title of the SKU"""
    row = [""] * len(InventoryColumns)
    row[InventoryColumns.HANDLE] = "handle"
    row[InventoryColumns.TITLE] = TITLES.get(sku, "Title")
    row[InventoryColumns.OPTION1_NAME] = "Size"
    row[InventoryColumns.OPTION1_VALUE] = "M"
    row[InventoryColumns.SKU] = sku
    row[InventoryColumns.HS_CODE] = hs
    row[InventoryColumns.COO] = coo
    row[InventoryColumns.LOCATION] = "Hamburg Store IH Germany"
    for column in (InventoryColumns.INCOMING, InventoryColumns.UNAVAILABLE,
                   InventoryColumns.COMMITTED, InventoryColumns.AVAILABLE,
                   InventoryColumns.ON_HAND_CURRENT):
        row[column] = "0"
    row[InventoryColumns.US_HTS_CODE] = us_hts
    return row


def make_codes_row(sku: str, codes: Codes) -> list[str]:
    """Create a valid CSV row with the COO, HS, and US HTS Code of the given codes"""
    return make_row(sku, codes.coo, codes.hs, dict(codes.country_hs)["US"])


class FakeResponse:
    """A requests.Response that returns a fixed result"""
    def __init__(self, result=None, http_error=False, bad_json=False):
        self.result = result
        self.http_error = http_error
        self.bad_json = bad_json

    def raise_for_status(self):
        """Raise an HTTPError if this response is an HTTP error"""
        if self.http_error:
            raise requests.HTTPError("401 Client Error: Unauthorized")

    def json(self):
        """Return the result, or raise ValueError for invalid JSON"""
        if self.bad_json:
            raise ValueError("Expecting value")
        return self.result


class FakeSession:
    """A requests.Session that returns the given responses in order"""
    def __init__(self, *responses):
        self.responses = list(responses)
        self.posts = []

    def post(self, url, json, timeout):
        """Record the request and return the next response"""
        self.posts.append((url, json, timeout))
        return self.responses.pop(0)


def ok_result(data, available=2000):
    """A successful GraphQL result with the given remaining budget"""
    return {"data": data, "extensions": {"cost": {"requestedQueryCost": 10, "throttleStatus": {
        "maximumAvailable": 2000.0, "currentlyAvailable": available, "restoreRate": 100.0}}}}


def throttled_result(requested=300, available=100):
    """A GraphQL result rejected because of throttling"""
    return {"errors": [{"message": "Throttled", "extensions": {"code": "THROTTLED"}}],
            "extensions": {"cost": {"requestedQueryCost": requested, "throttleStatus": {
                "maximumAvailable": 2000.0, "currentlyAvailable": available,
                "restoreRate": 100.0}}}}


@pytest.fixture(name="sleeps")
def fixture_sleeps(monkeypatch):
    """Replace time.sleep and record the sleep durations"""
    durations = []
    monkeypatch.setattr(upload_to_shopify.time, "sleep", durations.append)
    return durations


# _get_csv_sku_to_codes

def test_csv_sku_to_codes_valid():
    """Rows for the same SKU are merged and rows without an SKU are skipped"""
    rows = [make_codes_row("IHT-1610-WHT", TSHIRT_CODES),
            make_codes_row("IHT-1610-WHT", TSHIRT_CODES),
            make_codes_row("IH-634S", JEANS_CODES),
            make_codes_row("", JEANS_CODES)]
    assert upload_to_shopify._get_csv_sku_to_codes(iter(rows), len(HEADER)) == {
        "IHT-1610-WHT": TSHIRT_CODES, "IH-634S": JEANS_CODES}


def test_csv_sku_to_codes_has_every_country():
    """The codes of a SKU include the HS code of every country in the table"""
    rows = [make_codes_row("IH-634S", JEANS_CODES)]
    codes = upload_to_shopify._get_csv_sku_to_codes(iter(rows), len(HEADER))["IH-634S"]
    assert dict(codes.country_hs) == {"US": "6203424511", "GB": "6203423100", "CH": "62034200",
                                      "NO": "62034209", "CA": "6203420041", "AU": "6203420002"}


def test_csv_sku_to_codes_unknown_category(caplog):
    """A SKU and title without a product category returns None"""
    rows = [make_row("IH-999", "JP", "610910", "6109100012")]
    assert upload_to_shopify._get_csv_sku_to_codes(iter(rows), len(HEADER)) is None
    assert "No product category for SKU IH-999" in caplog.text


def test_csv_sku_to_codes_us_hts_does_not_match_category(caplog):
    """A US HTS Code in the CSV that differs from the product category returns None"""
    rows = [make_row("IHT-1610-WHT", "JP", "610910", "6109100004")]
    assert upload_to_shopify._get_csv_sku_to_codes(iter(rows), len(HEADER)) is None
    assert "does not match COTTON_T_SHIRT (6109100012)" in caplog.text


def test_csv_sku_to_codes_logs_rows_without_sku(caplog):
    """Rows without an SKU are counted in a warning"""
    rows = [make_codes_row("", TSHIRT_CODES), make_codes_row("", JEANS_CODES)]
    assert upload_to_shopify._get_csv_sku_to_codes(iter(rows), len(HEADER)) == {}
    assert "2 rows do not have an SKU" in caplog.text


@pytest.mark.parametrize("codes", [
    ("XX", "610910", "6109100012"),
    ("JP", "610910", "610910001"),
    ("JP", "610910", "61091000１2"),
    ("JP", "610910", "610910001A"),
    ("JP", "620342", "6109100012"),
], ids=["invalid coo", "short us hts", "non-ascii us hts", "non-digit us hts",
        "hs not prefix of us hts"])
def test_csv_sku_to_codes_invalid_codes(codes):
    """Invalid codes in a row return None"""
    rows = [make_row("IHT-1610-WHT", *codes)]
    assert upload_to_shopify._get_csv_sku_to_codes(iter(rows), len(HEADER)) is None


@pytest.mark.parametrize("codes", [
    ("CN", "610910", "6109100012"),
    ("JP", "610990", "6109901060"),
    ("JP", "610910", "6109100004"),
], ids=["different coo", "different hs", "different us hts"])
def test_csv_sku_to_codes_inconsistent_codes(codes):
    """Different codes for the same SKU return None"""
    rows = [make_codes_row("IHT-1610-WHT", TSHIRT_CODES), make_row("IHT-1610-WHT", *codes)]
    assert upload_to_shopify._get_csv_sku_to_codes(iter(rows), len(HEADER)) is None


def test_csv_sku_to_codes_invalid_row():
    """A row that fails validation returns None"""
    row = make_codes_row("IHT-1610-WHT", TSHIRT_CODES)
    row[InventoryColumns.LOCATION] = ""
    assert upload_to_shopify._get_csv_sku_to_codes(iter([row]), len(HEADER)) is None


# _create_session

@pytest.fixture(name="shopify_env")
def fixture_shopify_env(monkeypatch):
    """Set the Shopify environment variables"""
    monkeypatch.setenv("SHOPIFY_STORE", "test-store.myshopify.com")
    monkeypatch.setenv("SHOPIFY_CLIENT_ID", "client-id")
    monkeypatch.setenv("SHOPIFY_CLIENT_SECRET", "client-secret")


def test_create_session(shopify_env, monkeypatch):  # pylint: disable=unused-argument
    """A token is requested with the client credentials and set on the session"""
    requests_made = []

    def fake_post(url, timeout, data):
        requests_made.append((url, data))
        return FakeResponse({"access_token": "token"})

    monkeypatch.setattr(upload_to_shopify.requests, "post", fake_post)
    session, graphql_url = upload_to_shopify._create_session()
    assert session.headers["X-Shopify-Access-Token"] == "token"
    assert graphql_url == GRAPHQL_URL
    assert requests_made == [("https://test-store.myshopify.com/admin/oauth/access_token",
                              {"grant_type": "client_credentials", "client_id": "client-id",
                               "client_secret": "client-secret"})]


@pytest.mark.parametrize("variable", ["SHOPIFY_STORE", "SHOPIFY_CLIENT_ID",
                                      "SHOPIFY_CLIENT_SECRET"])
def test_create_session_missing_variable(shopify_env, monkeypatch, variable):  # pylint: disable=unused-argument
    """A missing environment variable returns None without a request"""
    monkeypatch.delenv(variable)
    monkeypatch.setattr(upload_to_shopify.requests, "post",
                        lambda *args, **kwargs: pytest.fail("unexpected request"))
    assert upload_to_shopify._create_session() is None


@pytest.mark.parametrize("response", [
    FakeResponse(http_error=True),
    FakeResponse(bad_json=True),
    FakeResponse({"error": "invalid_client"}),
], ids=["http error", "invalid json", "no access token"])
def test_create_session_failure(shopify_env, monkeypatch, response):  # pylint: disable=unused-argument
    """A failed token request returns None"""
    monkeypatch.setattr(upload_to_shopify.requests, "post", lambda *args, **kwargs: response)
    assert upload_to_shopify._create_session() is None


def test_create_session_connection_error(shopify_env, monkeypatch):  # pylint: disable=unused-argument
    """A connection error returns None"""
    def fake_post(*args, **kwargs):
        raise requests.ConnectionError("no network")

    monkeypatch.setattr(upload_to_shopify.requests, "post", fake_post)
    assert upload_to_shopify._create_session() is None


# _graphql

def test_graphql_returns_data(sleeps):
    """A successful query returns its data without sleeping"""
    session = FakeSession(FakeResponse(ok_result({"shop": {"name": "Test"}})))
    assert upload_to_shopify._graphql(session, GRAPHQL_URL, "query", {"a": 1}) == {
        "shop": {"name": "Test"}}
    assert session.posts == [(GRAPHQL_URL, {"query": "query", "variables": {"a": 1}}, 60)]
    assert not sleeps


@pytest.mark.parametrize("response", [
    FakeResponse(http_error=True),
    FakeResponse(bad_json=True),
    FakeResponse({"errors": [{"message": "Field 'x' doesn't exist"}]}),
], ids=["http error", "invalid json", "graphql error"])
def test_graphql_failure(sleeps, response):
    """A failed query returns None without retrying"""
    session = FakeSession(response)
    assert upload_to_shopify._graphql(session, GRAPHQL_URL, "query", {}) is None
    assert len(session.posts) == 1
    assert not sleeps


def test_graphql_low_budget_sleeps(sleeps, caplog):
    """A low remaining budget sleeps until the budget is half full"""
    caplog.set_level(logging.INFO)
    session = FakeSession(FakeResponse(ok_result({"x": 1}, available=300)))
    assert upload_to_shopify._graphql(session, GRAPHQL_URL, "query", {}) == {"x": 1}
    assert sleeps == [7.0]
    assert "budget low" in caplog.text


def test_graphql_throttled_then_success(sleeps, caplog):
    """A throttled query waits for the requested cost and is retried"""
    session = FakeSession(FakeResponse(throttled_result(requested=300, available=100)),
                          FakeResponse(ok_result({"x": 1})))
    assert upload_to_shopify._graphql(session, GRAPHQL_URL, "query", {}) == {"x": 1}
    assert len(session.posts) == 2
    assert sleeps == [3.0]
    assert "throttled" in caplog.text


def test_graphql_throttled_too_often(sleeps):
    """A query throttled on every attempt returns None after the maximum retries"""
    retries = upload_to_shopify.MAX_THROTTLE_RETRIES
    session = FakeSession(*[FakeResponse(throttled_result()) for _ in range(retries + 1)])
    assert upload_to_shopify._graphql(session, GRAPHQL_URL, "query", {}) is None
    assert len(session.posts) == retries + 1
    assert len(sleeps) == retries


def test_graphql_throttled_without_cost(sleeps):
    """A throttled query without cost information is not retried"""
    result = throttled_result()
    del result["extensions"]
    session = FakeSession(FakeResponse(result))
    assert upload_to_shopify._graphql(session, GRAPHQL_URL, "query", {}) is None
    assert len(session.posts) == 1
    assert not sleeps


# _get_shopify_sku_to_items

def make_variant(sku, item_id, coo="JP", hs=None, country_codes=(), more_country_codes=False):
    """Create a variant node as returned by the variants query"""
    return {"sku": sku, "inventoryItem": {
        "id": item_id, "countryCodeOfOrigin": coo, "harmonizedSystemCode": hs,
        "countryHarmonizedSystemCodes": {
            "pageInfo": {"hasNextPage": more_country_codes},
            "nodes": [{"countryCode": country, "harmonizedSystemCode": code}
                      for country, code in country_codes]}}}


def make_page(variants, end_cursor=None):
    """Create a page of the variants query"""
    return {"productVariants": {
        "pageInfo": {"hasNextPage": end_cursor is not None, "endCursor": end_cursor},
        "nodes": variants}}


def patch_graphql(monkeypatch, *pages):
    """Replace _graphql with one returning the given pages, and record the variables"""
    calls = []
    remaining = list(pages)

    def fake_graphql(session, graphql_url, query, variables):
        calls.append(dict(variables))
        return remaining.pop(0)

    monkeypatch.setattr(upload_to_shopify, "_graphql", fake_graphql)
    return calls


def test_shopify_sku_to_items_pages(monkeypatch):
    """All pages are read, passing the cursor of each page to the next"""
    calls = patch_graphql(
        monkeypatch,
        make_page([make_variant("IHT-1610-WHT", "gid/1", hs="610910",
                                country_codes=[("CA", "6109100000"), ("US", "6109100012")])],
                  end_cursor="cursor1"),
        make_page([make_variant("IHT-1610-WHT", "gid/2"),
                   make_variant("IH-634S", "gid/3", country_codes=[("CA", "6203420000")])]))
    assert upload_to_shopify._get_shopify_sku_to_items(None, GRAPHQL_URL) == {
        "IHT-1610-WHT": [("gid/1", Codes("JP", "610910", (("CA", "6109100000"),
                                                          ("US", "6109100012")))),
                         ("gid/2", Codes("JP", None, ()))],
        "IH-634S": [("gid/3", Codes("JP", None, (("CA", "6203420000"),)))]}
    assert [call["cursor"] for call in calls] == [None, "cursor1"]


def test_shopify_sku_to_items_skips_variants_without_sku(monkeypatch, caplog):
    """Variants without an SKU are skipped and counted in a warning"""
    patch_graphql(monkeypatch, make_page([make_variant(None, "gid/1"),
                                          make_variant("", "gid/2"),
                                          make_variant("IH-634S", "gid/3")]))
    assert upload_to_shopify._get_shopify_sku_to_items(None, GRAPHQL_URL) == {
        "IH-634S": [("gid/3", Codes("JP", None, ()))]}
    assert "2 variants do not have an SKU" in caplog.text


def test_shopify_sku_to_items_too_many_country_codes(monkeypatch):
    """An item with more country codes than were read returns None"""
    patch_graphql(monkeypatch, make_page([make_variant("IH-634S", "gid/1",
                                                       more_country_codes=True)]))
    assert upload_to_shopify._get_shopify_sku_to_items(None, GRAPHQL_URL) is None


def test_shopify_sku_to_items_query_failure(monkeypatch):
    """A failed query on a later page returns None instead of partial results"""
    patch_graphql(monkeypatch, make_page([make_variant("IH-634S", "gid/1")], end_cursor="c1"),
                  None)
    assert upload_to_shopify._get_shopify_sku_to_items(None, GRAPHQL_URL) is None


# _create_id_to_updates

def test_create_id_to_updates():
    """Only items whose codes differ from the CSV are uploaded, with the CSV codes"""
    csv_sku_to_codes = {"IHT-1610-WHT": TSHIRT_CODES, "IH-634S": JEANS_CODES}
    shopify_sku_to_items = {
        "IHT-1610-WHT": [("gid/1", TSHIRT_CODES), ("gid/2", Codes("JP", None, ()))],
        "IH-634S": [("gid/3", JEANS_CODES)],
        "IH-ONLY-IN-SHOPIFY": [("gid/4", Codes(None, None, ()))]}
    id_to_updates, problem_skus = upload_to_shopify._create_id_to_updates(csv_sku_to_codes,
                                                                         shopify_sku_to_items)
    assert id_to_updates == {"gid/2": TSHIRT_UPDATE}
    assert not problem_skus


def test_create_id_to_updates_sku_not_in_shopify():
    """SKUs in the CSV but not in Shopify are returned as problems"""
    id_to_updates, problem_skus = upload_to_shopify._create_id_to_updates(
        {"IH-634S": JEANS_CODES, "IH-MISSING": TSHIRT_CODES},
        {"IH-634S": [("gid/3", Codes("JP", None, ()))]})
    assert id_to_updates == {"gid/3": JEANS_UPDATE}
    assert problem_skus == ["IH-MISSING"]


def test_create_id_to_updates_replaces_different_country_code():
    """An item whose code for a country differs from the table is uploaded"""
    us_only = Codes("JP", JEANS_CODES.hs, (("US", "6203424518"),))
    id_to_updates, problem_skus = upload_to_shopify._create_id_to_updates(
        {"IH-634S": JEANS_CODES}, {"IH-634S": [("gid/3", us_only)]})
    assert id_to_updates == {"gid/3": JEANS_UPDATE}
    assert not problem_skus


def test_create_id_to_updates_keeps_other_country_codes(caplog):
    """The code of a country outside the table is kept: it is not sent, and it is expected to be
    stored afterwards. It does not block the upload and is not logged."""
    stored = Codes("JP", None, (("NZ", "6203420100"), ("US", "6203424518")))
    id_to_updates, problem_skus = upload_to_shopify._create_id_to_updates(
        {"IH-634S": JEANS_CODES}, {"IH-634S": [("gid/3", stored)]})
    expected = Codes("JP", JEANS_CODES.hs,
                     tuple(sorted(JEANS_CODES.country_hs + (("NZ", "6203420100"),))))
    assert id_to_updates == {"gid/3": ItemUpdate(JEANS_CODES, expected)}
    assert not problem_skus
    assert not caplog.records


def test_create_id_to_updates_already_synced_with_other_country_code(caplog):
    """An item that matches the table and has a code for another country is not uploaded"""
    caplog.set_level(logging.INFO)
    stored = Codes("JP", JEANS_CODES.hs,
                   tuple(sorted(JEANS_CODES.country_hs + (("NZ", "6203420100"),))))
    id_to_updates, problem_skus = upload_to_shopify._create_id_to_updates(
        {"IH-634S": JEANS_CODES}, {"IH-634S": [("gid/3", stored)]})
    assert id_to_updates == {}
    assert not problem_skus
    assert "already synced" in caplog.text


def test_create_id_to_updates_keeps_blank_table_country_code(caplog):
    """A stored code for a country that the table leaves blank is kept, with a warning,
    because it may be left over from an earlier classification"""
    without_gb = Codes("JP", JEANS_CODES.hs,
                       tuple(pair for pair in JEANS_CODES.country_hs if pair[0] != "GB"))
    stored = Codes("JP", JEANS_CODES.hs, (("GB", "6203423500"),))
    id_to_updates, problem_skus = upload_to_shopify._create_id_to_updates(
        {"IH-634S": without_gb}, {"IH-634S": [("gid/3", stored)]})
    assert id_to_updates == {"gid/3": ItemUpdate(without_gb, JEANS_CODES._replace(
        country_hs=tuple(sorted(without_gb.country_hs + (("GB", "6203423500"),)))))}
    assert not problem_skus
    assert "keeps country HS codes [('GB', '6203423500')] that the table leaves blank" in caplog.text


def test_create_id_to_updates_already_synced(caplog):
    """Nothing is uploaded when Shopify already matches the CSV"""
    caplog.set_level(logging.INFO)
    id_to_updates, problem_skus = upload_to_shopify._create_id_to_updates(
        {"IH-634S": JEANS_CODES}, {"IH-634S": [("gid/3", JEANS_CODES)]})
    assert id_to_updates == {}
    assert not problem_skus
    assert "already synced" in caplog.text


# _upload_codes_to_shopify

def make_update_result(item_id, codes, user_errors=(), more_country_codes=False):
    """Create the result of the update mutation, with the codes Shopify stored"""
    return {"inventoryItemUpdate": {
        "inventoryItem": make_variant(None, item_id, coo=codes.coo, hs=codes.hs,
                                      country_codes=codes.country_hs,
                                      more_country_codes=more_country_codes)["inventoryItem"],
        "userErrors": list(user_errors)}}


def test_upload_codes(monkeypatch):
    """Each item is updated with its COO, HS code and the HS code of every country"""
    calls = patch_graphql(monkeypatch, make_update_result("gid/1", TSHIRT_CODES),
                          make_update_result("gid/2", JEANS_CODES))
    assert upload_to_shopify._upload_codes_to_shopify(
        None, GRAPHQL_URL, {"gid/1": TSHIRT_UPDATE, "gid/2": JEANS_UPDATE})
    assert calls[0] == {"id": "gid/1", "input": {
        "countryCodeOfOrigin": "JP", "harmonizedSystemCode": "610910",
        "countryHarmonizedSystemCodes": [
            {"countryCode": country, "harmonizedSystemCode": code}
            for country, code in TSHIRT_CODES.country_hs]}}
    assert calls[1]["input"]["countryHarmonizedSystemCodes"] == [
        {"countryCode": "AU", "harmonizedSystemCode": "6203420002"},
        {"countryCode": "CA", "harmonizedSystemCode": "6203420041"},
        {"countryCode": "CH", "harmonizedSystemCode": "62034200"},
        {"countryCode": "GB", "harmonizedSystemCode": "6203423100"},
        {"countryCode": "NO", "harmonizedSystemCode": "62034209"},
        {"countryCode": "US", "harmonizedSystemCode": "6203424511"}]


def test_upload_codes_keeps_other_country_code(monkeypatch):
    """A kept code of another country is not sent, but must still be stored afterwards"""
    expected = Codes("JP", JEANS_CODES.hs,
                     tuple(sorted(JEANS_CODES.country_hs + (("NZ", "6203420100"),))))
    calls = patch_graphql(monkeypatch, make_update_result("gid/1", expected))
    assert upload_to_shopify._upload_codes_to_shopify(
        None, GRAPHQL_URL, {"gid/1": ItemUpdate(JEANS_CODES, expected)})
    sent = calls[0]["input"]["countryHarmonizedSystemCodes"]
    assert "NZ" not in [country_code["countryCode"] for country_code in sent]


def test_upload_codes_other_country_code_lost(monkeypatch, caplog):
    """An upload that loses a kept code of another country fails"""
    expected = Codes("JP", JEANS_CODES.hs,
                     tuple(sorted(JEANS_CODES.country_hs + (("NZ", "6203420100"),))))
    patch_graphql(monkeypatch, make_update_result("gid/1", JEANS_CODES))
    assert not upload_to_shopify._upload_codes_to_shopify(
        None, GRAPHQL_URL, {"gid/1": ItemUpdate(JEANS_CODES, expected)})
    assert "gid/1 stored" in caplog.text


def test_upload_codes_nothing_to_upload(monkeypatch):
    """No items means no requests"""
    calls = patch_graphql(monkeypatch)
    assert upload_to_shopify._upload_codes_to_shopify(None, GRAPHQL_URL, {})
    assert not calls


@pytest.mark.parametrize("result", [
    None,
    make_update_result("gid/1", TSHIRT_CODES,
                       user_errors=[{"field": ["id"], "message": "Inventory item does not exist"}]),
    make_update_result("gid/1", Codes("JP", "610910", TSHIRT_CODES.country_hs[1:])),
    make_update_result("gid/1", Codes("JP", "6109.10", TSHIRT_CODES.country_hs)),
    make_update_result("gid/1", Codes("JP", "610910", TSHIRT_CODES.country_hs
                                      + (("MX", "6109100000"),))),
    make_update_result("gid/1", TSHIRT_CODES, more_country_codes=True),
], ids=["request failed", "user errors", "country code not stored", "hs stored differently",
        "extra country code stored", "too many country codes"])
def test_upload_codes_failure_continues(monkeypatch, caplog, result):
    """A failed item is logged, the remaining items are still uploaded, and False is returned"""
    calls = patch_graphql(monkeypatch, result, make_update_result("gid/2", JEANS_CODES))
    assert not upload_to_shopify._upload_codes_to_shopify(
        None, GRAPHQL_URL, {"gid/1": TSHIRT_UPDATE, "gid/2": JEANS_UPDATE})
    assert [call["id"] for call in calls] == ["gid/1", "gid/2"]
    assert "gid/1" in caplog.text
    assert "1 of 2 inventory items failed" in caplog.text


def test_upload_codes_logs_progress(monkeypatch, caplog):
    """Progress is logged every PROGRESS_INTERVAL items"""
    caplog.set_level(logging.INFO)
    monkeypatch.setattr(upload_to_shopify, "PROGRESS_INTERVAL", 2)
    id_to_updates = {f"gid/{i}": TSHIRT_UPDATE for i in range(5)}
    patch_graphql(monkeypatch, *[make_update_result(item_id, TSHIRT_CODES)
                                 for item_id in id_to_updates])
    assert upload_to_shopify._upload_codes_to_shopify(None, GRAPHQL_URL, id_to_updates)
    assert "Processed 2 of 5 inventory items (0 failed)" in caplog.text
    assert "Processed 4 of 5 inventory items (0 failed)" in caplog.text
    assert "Uploaded codes for 5 inventory items" in caplog.text



def test_upload_codes_progress_counts_failures(monkeypatch, caplog):
    """Progress messages include the number of failed items so far"""
    caplog.set_level(logging.INFO)
    monkeypatch.setattr(upload_to_shopify, "PROGRESS_INTERVAL", 2)
    patch_graphql(monkeypatch, None, make_update_result("gid/2", TSHIRT_CODES))
    assert not upload_to_shopify._upload_codes_to_shopify(
        None, GRAPHQL_URL, {"gid/1": TSHIRT_UPDATE, "gid/2": TSHIRT_UPDATE})
    assert "Processed 2 of 2 inventory items (1 failed)" in caplog.text


# upload_to_shopify

def write_csv(path, rows, header=None):
    """Write an inventory CSV to path"""
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER if header is None else header)
        writer.writerows(rows)


@pytest.fixture(name="uploads")
def fixture_uploads(monkeypatch):
    """Mock the Shopify API calls of upload_to_shopify and record the uploads"""
    uploaded = []
    monkeypatch.setattr(upload_to_shopify, "_create_session", lambda: ("session", GRAPHQL_URL))
    monkeypatch.setattr(upload_to_shopify, "_get_shopify_sku_to_items", lambda session, url: {
        "IHT-1610-WHT": [("gid/1", TSHIRT_CODES), ("gid/2", Codes("JP", None, ()))]})

    def fake_upload(session, graphql_url, id_to_updates):
        uploaded.append(id_to_updates)
        return True

    monkeypatch.setattr(upload_to_shopify, "_upload_codes_to_shopify", fake_upload)
    return uploaded


def test_upload_to_shopify(tmp_path, uploads):
    """Changed items are passed to the upload"""
    input_file = tmp_path / "input.csv"
    write_csv(input_file, [make_codes_row("IHT-1610-WHT", TSHIRT_CODES)])
    assert upload_to_shopify.upload_to_shopify(str(input_file))
    assert uploads == [{"gid/2": TSHIRT_UPDATE}]


def test_upload_to_shopify_sku_not_in_shopify(tmp_path, uploads):
    """A CSV SKU missing from Shopify fails before anything is uploaded"""
    input_file = tmp_path / "input.csv"
    write_csv(input_file, [make_codes_row("IHT-1610-WHT", TSHIRT_CODES),
                           make_codes_row("IH-634S", JEANS_CODES)])
    assert not upload_to_shopify.upload_to_shopify(str(input_file))
    assert not uploads


def test_upload_to_shopify_without_us_hts_column(tmp_path, uploads):
    """A CSV without the US HTS column fails before anything is uploaded"""
    input_file = tmp_path / "input.csv"
    write_csv(input_file, [make_codes_row("IHT-1610-WHT", TSHIRT_CODES)[:-1]], header=HEADER[:-1])
    assert not upload_to_shopify.upload_to_shopify(str(input_file))
    assert not uploads


def test_upload_to_shopify_empty_file(tmp_path, uploads):
    """An empty file fails"""
    input_file = tmp_path / "input.csv"
    input_file.write_text("", encoding="utf-8")
    assert not upload_to_shopify.upload_to_shopify(str(input_file))
    assert not uploads


def test_upload_to_shopify_session_failure(tmp_path, uploads, monkeypatch):
    """A failure to connect to Shopify fails before anything is uploaded"""
    monkeypatch.setattr(upload_to_shopify, "_create_session", lambda: None)
    input_file = tmp_path / "input.csv"
    write_csv(input_file, [make_codes_row("IHT-1610-WHT", TSHIRT_CODES)])
    assert not upload_to_shopify.upload_to_shopify(str(input_file))
    assert not uploads


def test_upload_to_shopify_dry_run(tmp_path, uploads, caplog):
    """A dry run logs the planned changes without uploading"""
    caplog.set_level(logging.INFO)
    input_file = tmp_path / "input.csv"
    write_csv(input_file, [make_codes_row("IHT-1610-WHT", TSHIRT_CODES)])
    assert upload_to_shopify.upload_to_shopify(str(input_file), dry_run=True)
    assert not uploads
    assert "Would update gid/2 (SKU IHT-1610-WHT)" in caplog.text
    assert "Would update gid/1" not in caplog.text
    assert "1 inventory items would be updated" in caplog.text


def test_upload_to_shopify_dry_run_sku_not_in_shopify(tmp_path, uploads, caplog):
    """A dry run still logs the planned changes, but fails if a SKU is missing from Shopify"""
    caplog.set_level(logging.INFO)
    input_file = tmp_path / "input.csv"
    write_csv(input_file, [make_codes_row("IHT-1610-WHT", TSHIRT_CODES),
                           make_codes_row("IH-634S", JEANS_CODES)])
    assert not upload_to_shopify.upload_to_shopify(str(input_file), dry_run=True)
    assert not uploads
    assert "Would update gid/2" in caplog.text
    assert "IH-634S in CSV but not Shopify" in caplog.text


def test_upload_cli_dry_run(tmp_path, uploads):
    """The --dry-run option of the upload CLI does not upload"""
    input_file = tmp_path / "input.csv"
    write_csv(input_file, [make_codes_row("IHT-1610-WHT", TSHIRT_CODES)])
    result = CliRunner().invoke(upload_to_shopify.cli,
                                ["--input-file", str(input_file), "--dry-run"])
    assert result.exit_code == 0
    assert not uploads


def test_create_codes_cli_dry_run_requires_upload(tmp_path):
    """--dry-run without --upload is a usage error"""
    result = CliRunner().invoke(create_codes.cli, [
        "--input-file", "data/test/valid.csv", "--output-file", str(tmp_path / "out.csv"),
        "--dry-run"])
    assert result.exit_code == 2
    assert "--dry-run requires --upload" in result.output
