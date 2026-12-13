"""
Utilities for CSV files
"""

import csv
import logging

from .columns import (InputSource,
                      InventoryColumns, inventory_header_map,
                      CohubColumns, cohub_header_map)

def validate_header(header: list[str], header_columns, header_map) -> bool:
    """ Validate the header in the CSV file """

    # Validate header length
    header_length = len(header)
    expected_header_length = len(header_columns)
    if header_length != expected_header_length:
        logging.error("Observed %s header columns but expected %s header columns",
                      len(header),
                      expected_header_length)
        return False

    # Validate each entry in the header
    for column in range(header_length):
        expected_title = header_map[column]
        if header[column] != expected_title:
            logging.error("Observed header field %s in column %d but expected %s",
                          header[column], column, expected_title)
            return False

    return True


def validate_row(row_number: int, header_length: int, row: list[str]):
    """
    Validate a row in the CSV file by checking if row length is same as header length
    """

    row_length = len(row)

    if row_length != header_length:
        logging.error("Header has length %d but row %d has length %d",
                      header_length, row_number, row_length)
        return False

    return True


def get_quantity_dict(input_source: InputSource,
                      input_file: str) -> dict[tuple[str, str, str], int] | None:
    """ Get a dictionary from (sku, title, item_options) to quantity """

    if input_source == InputSource.COHUB:
        input_source_name = "CoHub"
        columns = CohubColumns
        header_map = cohub_header_map
        column_on_hand = CohubColumns.PREVIOUS_QUANTITY
        column_title = CohubColumns.ITEM_NAME
        column_sku = CohubColumns.SKU
    else:
        input_source_name = "Shopify"
        columns = InventoryColumns
        header_map = inventory_header_map
        column_on_hand = InventoryColumns.ON_HAND_CURRENT
        column_title = InventoryColumns.TITLE
        column_sku = InventoryColumns.SKU

    try:
        with open(input_file, 'r', encoding='utf-8', newline="") as f_input:
            reader = csv.reader(f_input, strict=True)

            # Get and validate header
            try:
                header = next(reader)
            except StopIteration as e:
                logging.error("Error getting %s header: %s", input_source_name, e)
                return None

            if not validate_header(header, columns, header_map):
                logging.error("%s header validation failed", input_source_name)
                return None

            # Loop over rows and build dictionary
            quantity_dict = {}
            for row_number, row in enumerate(reader, start=2):
                if not validate_row(row_number, len(header), row):
                    logging.error("%s row validation failed for row %d",
                                  input_source_name,
                                  row_number)
                    return None

                if input_source == InputSource.SHOPIFY:
                    if row[InventoryColumns.LOCATION] != "Hamburg Store IH Germany":
                        continue
                    if row[InventoryColumns.AVAILABLE] == "not stocked":
                        continue
                else:
                    if row[CohubColumns.LOCATION_NAME] != "Hamburg Store IH Germany":
                        continue

                try:
                    on_hand_quantity = int(row[column_on_hand])
                except ValueError as e:
                    logging.error("%s row %d has invalid on-hand quantity (%s): %s",
                                  input_source_name, row_number, row[column_on_hand], e)
                    return None
                title = row[column_title]
                sku = row[column_sku]

                if input_source == InputSource.SHOPIFY:
                    option_1_name = row[InventoryColumns.OPTION1_NAME]
                    option_1_value = row[InventoryColumns.OPTION1_VALUE]
                    item_options = (option_1_name + ': ' +
                                    option_1_value if option_1_name != 'Title' and
                                    option_1_value != 'Default Title'
                                    else '')
                else:
                    item_options = row[CohubColumns.ITEM_OPTIONS]

                key = (sku, title, item_options)
                if key in quantity_dict:
                    logging.error("Key %s is duplicated in %s quantity dictionary",
                                  key,
                                  input_source_name)
                    return None
                quantity_dict[key] = on_hand_quantity

    except (OSError, csv.Error, UnicodeDecodeError) as e:
        logging.error("Cannot open %s input file %s: %s", input_source_name, input_file, e)
        return None

    return quantity_dict
