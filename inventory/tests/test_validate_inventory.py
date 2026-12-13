"""
Test validating the inventory CSV.
"""

import csv
from pathlib import Path

from inventory.validate_inventory import validate_inventory

TEST_DATA = Path(__file__).parent.parent / "data" / "test" / "inventory"


def read_reasons(output_file: Path) -> list[str]:
    """ Return the Reason column of each row in the output CSV, skipping the header """
    with open(output_file, 'r', encoding='utf-8', newline='') as f:
        rows = list(csv.reader(f))
    assert rows[0][-1] == "Reason"
    return [row[-1] for row in rows[1:]]


def test_valid_csv(tmp_path):
    """ Test that a valid CSV returns True and reports no rows """
    output_file = tmp_path / "output" / "valid_output.csv"
    assert validate_inventory(TEST_DATA / "valid.csv", output_file)
    assert not read_reasons(output_file)


def test_non_zero_committed(tmp_path):
    """ Test that a non-zero committed quantity returns False """
    output_file = tmp_path / "output" / "non_zero_committed_output.csv"
    assert not validate_inventory(TEST_DATA / "non_zero_committed.csv", output_file)
    assert read_reasons(output_file) == ["Committed not 0"]


def test_negative_available(tmp_path):
    """ Test that a negative available quantity returns False """
    output_file = tmp_path / "output" / "negative_available_output.csv"
    assert not validate_inventory(TEST_DATA / "negative_available.csv", output_file)
    assert read_reasons(output_file) == ["Available negative"]


def test_incorrect_on_hand(tmp_path):
    """ Test that an incorrect on-hand quantity returns False """
    output_file = tmp_path / "output" / "incorrect_on_hand_output.csv"
    assert not validate_inventory(TEST_DATA / "incorrect_on_hand.csv", output_file)
    assert read_reasons(output_file) == ["On Hand incorrect"]


def test_bad_quantity(tmp_path):
    """ Test that a non-numeric quantity returns False """
    output_file = tmp_path / "output" / "bad_quantity_output.csv"
    assert not validate_inventory(TEST_DATA / "bad_quantity.csv", output_file)
    assert read_reasons(output_file) == ["Bad quantities"]


def test_not_stocked_skipped(tmp_path):
    """ Test that a 'not stocked' row is skipped rather than reported as bad quantities """
    output_file = tmp_path / "output" / "not_stocked_output.csv"
    assert validate_inventory(TEST_DATA / "not_stocked.csv", output_file)
    assert not read_reasons(output_file)


def test_non_hamburg_skipped(tmp_path):
    """ Test that a row at another location is skipped even though its quantities are invalid """
    output_file = tmp_path / "output" / "non_hamburg_output.csv"
    assert validate_inventory(TEST_DATA / "non_hamburg.csv", output_file)
    assert not read_reasons(output_file)
