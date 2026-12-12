"""
Test validating the inventory CSV.
"""

from pathlib import Path

from inventory.validate_inventory import validate_inventory

def test_valid_csv(tmp_path):
    """ Test that a valid CSV returns True """
    output_file = tmp_path / "output" / "valid_output.csv"
    assert validate_inventory(Path(__file__).parent.parent / "data/test/valid.csv", output_file)
    assert output_file.is_file()

def test_non_zero_committed(tmp_path):
    """ Test that a non-zero committed quantity returns False """
    output_file = tmp_path / "output" / "non_zero_committed_output.csv"
    assert not validate_inventory(Path(__file__).parent.parent /
                                  "data/test/non_zero_committed.csv",
                                  output_file)
    assert output_file.is_file()

def test_negative_available(tmp_path):
    """ Test that a negative available quantity returns False """
    output_file = tmp_path / "output" / "negative_available_output.csv"
    assert not validate_inventory(Path(__file__).parent.parent /
                                  "data/test/negative_available.csv",
                                  output_file)
    assert output_file.is_file()

def test_incorrect_on_hand(tmp_path):
    """ Test that an incorrect on-hand quantity returns False """
    output_file = tmp_path / "output" / "incorrect_on_hand_output.csv"
    assert not validate_inventory(Path(__file__).parent.parent /
                                  "data/test/incorrect_on_hand.csv",
                                  output_file)
    assert output_file.is_file()

def test_bad_quantity(tmp_path):
    """ Test that a bad quantity quantity returns False """
    output_file = tmp_path / "output" / "bad_quantity_output.csv"
    assert not validate_inventory(Path(__file__).parent.parent /
                                  "data/test/bad_quantity.csv",
                                  output_file)
    assert output_file.is_file()
