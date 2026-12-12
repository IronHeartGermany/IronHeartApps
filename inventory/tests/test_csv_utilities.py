"""
Test the validation of the CSV utilities.
"""

import csv
from pathlib import Path

from inventory import csv_utilities

from inventory.columns import InventoryColumns, inventory_header_map

def test_valid_csv():
    """ Test that a valid CSV returns True when validating the header and row """
    with open(Path(__file__).parent.parent / "data/test/valid.csv", 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        assert csv_utilities.validate_header(header, InventoryColumns, inventory_header_map)
        row = next(reader)
        assert csv_utilities.validate_row(2, len(header), row)

def test_no_header():
    """ Test that a CSV without a header returns False in validation """
    with open(Path(__file__).parent.parent / "data/test/no_header.csv", 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        assert not csv_utilities.validate_header(header, InventoryColumns, inventory_header_map)

def test_short_header():
    """ Test that a CSV with a short header returns False in validation """
    with open(Path(__file__).parent.parent / "data/test/short_header.csv", 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        assert not csv_utilities.validate_header(header, InventoryColumns, inventory_header_map)

def test_short_row():
    """ Test that a CSV with a short row returns False in validation """
    with open(Path(__file__).parent.parent / "data/test/short_row.csv", 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        assert csv_utilities.validate_header(header, InventoryColumns, inventory_header_map)
        row = next(reader)
        assert not csv_utilities.validate_row(2, len(header), row)
