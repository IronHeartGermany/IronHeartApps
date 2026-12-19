"""
Test validating the CoHub summary report against the Shopify inventory.

All CoHub files are compared with the same Shopify file, data/test/cohub/shopify.csv.
It contains, at Hamburg:
  - IHSH-449-KHA Size: M (on hand 2) and Size: L (on hand 1)
  - BEE-NATURAL with no options (on hand 3)
  - Rats Elvis T-Shirt Black Size: M with no SKU (on hand 1)
  - Two gift cards, a hemming service and a return shipping item (on hand 0), which
    the CoHub files list with other quantities to check that they are skipped
It also contains rows that must be ignored: IHSH-449-KHA Size: XL ('not stocked')
and IHSH-449-KHA Size: M at DHL (on hand 9).
"""

import csv
import shutil
from pathlib import Path

from inventory.columns import QuantityComparisonColumns, quantity_comparison_header
from inventory.validate_cohub import validate_cohub

TEST_DATA = Path(__file__).parent.parent / "data" / "test"
COHUB_DATA = TEST_DATA / "cohub"
INVENTORY_DATA = TEST_DATA / "inventory"
SHOPIFY_FILE = COHUB_DATA / "shopify.csv"

KHAKI_TITLE = "IHSH-449-KHA - 8oz Military Work Shirt - Khaki"


def read_output(output_file: Path) -> list[list[str]]:
    """ Return the rows of the output CSV after checking the header """
    with open(output_file, 'r', encoding='utf-8', newline='') as f:
        rows = list(csv.reader(f))
    assert rows[0] == [quantity_comparison_header[column] for column in QuantityComparisonColumns]
    return rows[1:]


def test_matching_quantities(tmp_path):
    """ Test that matching quantities return True and report no rows """
    output_file = tmp_path / "output" / "match_output.csv"
    assert validate_cohub(COHUB_DATA / "cohub_match.csv", SHOPIFY_FILE, output_file)
    assert not read_output(output_file)


def test_quantity_mismatch(tmp_path):
    """ Test that a mismatched quantity returns False and is reported with the right columns """
    output_file = tmp_path / "output" / "mismatch_output.csv"
    assert not validate_cohub(COHUB_DATA / "cohub_mismatch.csv", SHOPIFY_FILE, output_file)

    rows = read_output(output_file)
    assert len(rows) == 1
    row = rows[0]
    assert row[QuantityComparisonColumns.SKU] == "IHSH-449-KHA"
    assert row[QuantityComparisonColumns.TITLE] == KHAKI_TITLE
    assert row[QuantityComparisonColumns.OPTION] == "Size: M"
    assert row[QuantityComparisonColumns.EXPECTED_QUANTITY_COHUB] == "5"
    assert row[QuantityComparisonColumns.EXPECTED_QUANTITY_SHOPIFY] == "2"


def test_skipped_rows(tmp_path):
    """
    Test that gift cards, hemming services, return shipping and non-Hamburg CoHub rows
    are skipped even though their quantities do not match Shopify
    """
    output_file = tmp_path / "output" / "skipped_output.csv"
    assert validate_cohub(COHUB_DATA / "cohub_skipped.csv", SHOPIFY_FILE, output_file)
    assert not read_output(output_file)


def test_cohub_row_not_in_shopify(tmp_path):
    """
    Test that a CoHub row with no matching Shopify row is logged but not reported.
    Change this test if missing rows should be reported as failures.
    """
    output_file = tmp_path / "output" / "not_in_shopify_output.csv"
    assert validate_cohub(COHUB_DATA / "cohub_not_in_shopify.csv", SHOPIFY_FILE, output_file)
    assert not read_output(output_file)


def test_duplicate_cohub_key(tmp_path):
    """ Test that a duplicated CoHub row returns False without writing the output """
    output_file = tmp_path / "output" / "duplicate_output.csv"
    assert not validate_cohub(COHUB_DATA / "cohub_duplicate.csv", SHOPIFY_FILE, output_file)
    assert not output_file.exists()


def test_bad_cohub_quantity(tmp_path):
    """ Test that a non-numeric CoHub quantity returns False without writing the output """
    output_file = tmp_path / "output" / "bad_quantity_output.csv"
    assert not validate_cohub(COHUB_DATA / "cohub_bad_quantity.csv", SHOPIFY_FILE, output_file)
    assert not output_file.exists()


def test_bad_shopify_header(tmp_path):
    """ Test that a Shopify file with the wrong header returns False """
    output_file = tmp_path / "output" / "bad_header_output.csv"
    assert not validate_cohub(COHUB_DATA / "cohub_match.csv",
                              INVENTORY_DATA / "short_header.csv",
                              output_file)
    assert not output_file.exists()


def test_identical_input_files():
    """ Test that using the same file for CoHub and Shopify returns False """
    assert not validate_cohub(SHOPIFY_FILE, SHOPIFY_FILE, "unused.csv")


def test_output_same_as_input(tmp_path):
    """ Test that an output file identical to either input returns False and is not changed """
    cohub_file = tmp_path / "cohub.csv"
    shopify_file = tmp_path / "shopify.csv"
    shutil.copy(COHUB_DATA / "cohub_match.csv", cohub_file)
    shutil.copy(SHOPIFY_FILE, shopify_file)
    cohub_before = cohub_file.read_bytes()
    shopify_before = shopify_file.read_bytes()

    assert not validate_cohub(cohub_file, shopify_file, cohub_file)
    assert not validate_cohub(cohub_file, shopify_file, shopify_file)
    assert cohub_file.read_bytes() == cohub_before
    assert shopify_file.read_bytes() == shopify_before
