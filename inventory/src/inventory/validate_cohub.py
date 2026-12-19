"""
Validate the CoHub file.

Compare the pre-inventory quantities in the CoHub summary report with the on-hand
quantities in a Shopify inventory file saved BEFORE the inventory took place.

These quantities are the expected quantities and should be the same in
both the CoHub and Shopify reports.  In 2026, it was observed that some CoHub
quantities differed from the Shopify quantities due to a bug in the CoHub code.
This resulted in having to use the Shopify quantities instead of the CoHub
quantities when preparing the inventory report.

An entry is printed in the output file for each entry in the CoHub file which
has an incorrect quantity.
"""

import csv
import logging
import os
from pathlib import Path
import sys
import tempfile

import click

from .columns import InputSource, QuantityComparisonColumns, quantity_comparison_header
from . import csv_utilities

@click.command()
@click.option('--input-file-cohub',
              required=True,
              type=click.Path(exists=True),
              help="CoHub summary report CSV file.")
@click.option('--input-file-shopify',
              required=True,
              type=click.Path(exists=True),
              help="Shopify Inventory CSV file (saved before inventory).")
@click.option('--output-file', required=True, help="Output CSV file.")
def cli(input_file_cohub, input_file_shopify, output_file):
    """Main function"""

    logging.basicConfig(level=logging.INFO)

    if validate_cohub(input_file_cohub, input_file_shopify, output_file):
        logging.info("CoHub quantity validation successful")
    else:
        logging.critical("CoHub quantity validation failed")
        sys.exit(1)

def validate_cohub(input_file_cohub: str, input_file_shopify: str, output_file: str) -> bool:
    """Validate the quantities in the CoHub file"""

    if Path(input_file_cohub).resolve() == Path(input_file_shopify).resolve():
        logging.error("CoHub and Shopify input files identical: %s", input_file_cohub)
        return False

    if Path(input_file_cohub).resolve() == Path(output_file).resolve():
        logging.error("CoHub input and output files identical: %s", input_file_cohub)
        return False

    if Path(input_file_shopify).resolve() == Path(output_file).resolve():
        logging.error("Shopify input and output files identical: %s", input_file_shopify)
        return False

    # Get the mapping for shopify quantities
    shopify_quantity_dict = csv_utilities.get_quantity_dict(InputSource.SHOPIFY, input_file_shopify)
    if shopify_quantity_dict is None:
        logging.error("Shopify quantity dictionary could not be constructed")
        return False

    # Get the mapping for CoHub quantities
    cohub_quantity_dict = csv_utilities.get_quantity_dict(InputSource.COHUB, input_file_cohub)
    if cohub_quantity_dict is None:
        logging.error("CoHub quantity dictionary could not be constructed")
        return False

    # Write the output CSV
    output_path = Path(output_file)
    temporary_path = None
    num_failures = 0
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with (tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="",
                dir=output_path.parent,
                prefix=f".{output_path.name}.",
                suffix=".tmp",
                delete=False,
            ) as f_output
        ):
            temporary_path = Path(f_output.name)
            writer = csv.writer(f_output)

            # Write output header
            output_header = []
            for column in QuantityComparisonColumns:
                output_header.append(quantity_comparison_header[column])
            writer.writerow(output_header)

            # Write output rows
            for key, cohub_value in cohub_quantity_dict.items():
                if any(word for word in ("Hemming Service",
                                         "Gift Card",
                                         "GESCHENKGUTSCHEIN",
                                         "Return Shipping") if word in key[1]):
                    continue

                if key not in shopify_quantity_dict:
                    logging.warning("Key %s not in Shopify dictionary", key)
                    continue
                shopify_value = shopify_quantity_dict[key]
                if shopify_value != cohub_value:
                    output_row = [None] * len(QuantityComparisonColumns)
                    output_row[QuantityComparisonColumns.SKU] = key[0]
                    output_row[QuantityComparisonColumns.TITLE] = key[1]
                    output_row[QuantityComparisonColumns.OPTION] = key[2]
                    output_row[QuantityComparisonColumns.EXPECTED_QUANTITY_COHUB] = cohub_value
                    output_row[QuantityComparisonColumns.EXPECTED_QUANTITY_SHOPIFY] = shopify_value
                    writer.writerow(output_row)
                    num_failures += 1

        # Move the temporary file to the output file
        os.replace(temporary_path, output_path)

        if num_failures != 0:
            logging.error("%d failures in CoHub validation", num_failures)
            return False
        logging.info("CoHub validation successful")
        return True

    except (OSError, csv.Error) as e:
        logging.error("CoHub validation failed: %s", e)
        return False

    finally:
        # If the temporary file is moved it no longer exists.
        # On failure, remove the incomplete temporary file.
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    cli.main()
