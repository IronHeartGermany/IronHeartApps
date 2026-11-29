'''
Export the HS codes per country of each product category to a CSV file for review.
'''

import csv
import logging
import sys

import click

from .country_codes import COUNTRY_CODES, Country

REFERENCE_CSV = "references/country_hs_codes.csv"


@click.command()
@click.option('--output-file', default=REFERENCE_CSV, show_default=True,
              type=click.Path(dir_okay=False),
              help="Output CSV file with one row per product category")
def cli(output_file):
    """Main function"""

    logging.basicConfig(level=logging.INFO)

    if export_country_codes(output_file):
        logging.info("Exported %d product categories to %s", len(COUNTRY_CODES), output_file)
    else:
        logging.critical("Export failed")
        sys.exit(1)


def get_country_code_rows() -> list[list[str]]:
    """Get the header and one row per product category, in the order of the table.
    Countries without a code are left empty."""
    rows = [["category", "description", *Country, "notes"]]
    for category, category_codes in COUNTRY_CODES.items():
        rows.append([category.name, category_codes.description,
                     *(category_codes.codes[country] or "" for country in Country),
                     category_codes.notes])
    return rows


def export_country_codes(output_file: str) -> bool:
    """Write the HS codes per country of each product category to output_file"""
    try:
        with open(output_file, 'w', encoding='utf-8', newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(get_country_code_rows())
    except OSError as e:
        logging.error("Could not write %s: %s", output_file, e)
        return False
    return True


if __name__ == "__main__":
    cli.main()
