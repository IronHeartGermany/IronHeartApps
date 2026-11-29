"""
Test the HS codes per country for each product category.
"""

import csv
from pathlib import Path

import pytest

from click.testing import CliRunner

from hs_coo_codes import export_country_codes
from hs_coo_codes.country_codes import (CODE_LENGTHS, COUNTRY_CODES, CategoryCodes, Country,
                                        get_country_codes, get_us_hts_code)
from hs_coo_codes.hs_codes import ProductCategory

REFERENCE_CSV = Path(__file__).parents[1] / "references" / "country_hs_codes.csv"

# Categories that countries classify under a different 6-digit HS code than the US, on purpose.
# COTTON_VEST_LINED is a sleeveless jacket (6201) in the US after CBP ruling H300624, but stays a
# vest (6211) elsewhere because the Explanatory Notes only name padded waistcoats in heading 6201.
DIFFERENT_HS_CODES = {
    ProductCategory.COTTON_VEST_LINED: {Country.GB, Country.CH, Country.NO, Country.CA, Country.AU},
}


def test_categories_are_unique():
    """ Test that no two categories are aliases of each other """
    assert len(ProductCategory.__members__) == len(list(ProductCategory))


def test_every_category_has_codes():
    """ Test that every category, and nothing else, is in the table """
    assert set(COUNTRY_CODES) == set(ProductCategory)


@pytest.mark.parametrize("category", list(ProductCategory), ids=lambda category: category.name)
def test_every_country_is_listed(category):
    """ Test that every country is listed, so a missing code is always a deliberate None """
    assert set(COUNTRY_CODES[category].codes) == set(Country)


@pytest.mark.parametrize("category", list(ProductCategory), ids=lambda category: category.name)
def test_us_hts_code_is_never_missing(category):
    """ Test that every category has a US HTS code """
    assert COUNTRY_CODES[category].codes[Country.US] is not None


@pytest.mark.parametrize("category", list(ProductCategory), ids=lambda category: category.name)
def test_code_lengths(category):
    """ Test that every code has only digits and the length used by its country """
    for country, code in COUNTRY_CODES[category].codes.items():
        if code is not None:
            assert code.isdigit() and len(code) == CODE_LENGTHS[country], f"{country} = {code}"


@pytest.mark.parametrize("category", list(ProductCategory), ids=lambda category: category.name)
def test_codes_share_the_hs_code(category):
    """ Test that every country's code starts with the same 6-digit HS code as the US code """
    hs_code = COUNTRY_CODES[category].codes[Country.US][:6]
    different = DIFFERENT_HS_CODES.get(category, set())
    for country, code in COUNTRY_CODES[category].codes.items():
        if code is not None:
            assert (code[:6] != hs_code) == (country in different), f"{country} = {code}"


@pytest.mark.parametrize("category", list(ProductCategory), ids=lambda category: category.name)
def test_every_category_is_described(category):
    """ Test that every category has a description, and notes when a country has no code """
    category_codes = COUNTRY_CODES[category]
    assert category_codes.description
    if None in category_codes.codes.values():
        assert category_codes.notes


def test_reference_csv_is_up_to_date():
    """ Test that the reference CSV for review is the export of the table.
    If this fails, run: pixi run export-country-codes """
    with open(REFERENCE_CSV, encoding="utf-8", newline="") as csv_file:
        rows = list(csv.reader(csv_file))
    assert rows == export_country_codes.get_country_code_rows()


def test_export_cli(tmp_path):
    """ Test that the export CLI writes one row per category after the header """
    output_file = tmp_path / "codes.csv"
    result = CliRunner().invoke(export_country_codes.cli, ["--output-file", str(output_file)])
    assert result.exit_code == 0
    with open(output_file, encoding="utf-8", newline="") as csv_file:
        rows = list(csv.DictReader(csv_file))
    assert len(rows) == len(ProductCategory)
    assert rows[0]["category"] == "JEANS_BLUE_DENIM"
    assert rows[0]["US"] == "6203424511"


def test_export_cli_unwritable_file(tmp_path):
    """ Test that the export CLI fails when the output file cannot be written """
    output_file = tmp_path / "missing-directory" / "codes.csv"
    result = CliRunner().invoke(export_country_codes.cli, ["--output-file", str(output_file)])
    assert result.exit_code == 1


def test_get_country_codes_leaves_out_missing_codes():
    """ Test that countries without a code are not uploaded """
    assert Country.GB not in get_country_codes(ProductCategory.WOOL_SWEATER_COARSE_KNIT)
    assert set(get_country_codes(ProductCategory.JEANS_BLUE_DENIM)) == set(Country)


def test_get_us_hts_code():
    """ Test that the US HTS code comes from the table """
    assert get_us_hts_code(ProductCategory.JEANS_BLUE_DENIM) == "6203424511"
    assert get_us_hts_code(ProductCategory.COTTON_OVERALLS_NOT_DENIM) == "6203422510"


def test_get_us_hts_code_missing(monkeypatch):
    """ Test that a missing US HTS code raises an error instead of returning None """
    trousers = COUNTRY_CODES[ProductCategory.COTTON_TROUSERS]
    codes = {**trousers.codes, Country.US: None}
    monkeypatch.setitem(COUNTRY_CODES, ProductCategory.COTTON_TROUSERS,
                        CategoryCodes(trousers.description, codes, trousers.notes))
    with pytest.raises(ValueError, match="COTTON_TROUSERS"):
        get_us_hts_code(ProductCategory.COTTON_TROUSERS)
