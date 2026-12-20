"""
Create the report for the Finanzamt

Reformat the CoHub summary report into the format needed for the Finanzamt.

TODO: Determine if the CoHub quantities can be used or we must take the quantities
directly from the Shopify Inventory.  In 2026, a CoHub bug required us to do this.
"""

import csv
import decimal
import logging
import os
from pathlib import Path
import sys
import tempfile

import click

from .columns import InputSource, CohubColumns, cohub_header_map, IronHeartColumns, iron_heart_header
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

    if create_report(input_file_cohub, input_file_shopify, output_file):
        logging.info("Iron Heart report creation successful")
    else:
        logging.critical("Iron Heart report creation failed")
        sys.exit(1)


def create_report(input_file_cohub: str, input_file_shopify: str, output_file: str) -> bool:
    """Create the Finanzamt report from the CoHub file"""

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

    # Write the output CSV
    output_path = Path(output_file)
    temporary_path = None

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with (open(input_file_cohub, 'r', encoding='utf-8', newline="") as f_input_cohub,
              tempfile.NamedTemporaryFile(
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
            reader = csv.reader(f_input_cohub, strict=True)
            writer = csv.writer(f_output)

            # Get header.  An exception indicates it's empty.
            try:
                header = next(reader)
            except StopIteration as e:
                logging.error("Error getting header: %s", e)
                return False

            # Validate header
            if not csv_utilities.validate_header(header, CohubColumns, cohub_header_map):
                logging.error("Header validation failed")
                return False

            # Write output header
            output_header = []
            for column in IronHeartColumns:
                output_header.append(iron_heart_header[column])
            writer.writerow(output_header)

            # Write output rows
            for row_number, row in enumerate(reader, start=2):
                if not csv_utilities.validate_row(row_number, len(header), row):
                    logging.error("Row validation failed for row %d", row_number)
                    return False

                sku = row[CohubColumns.SKU]
                title = row[CohubColumns.ITEM_NAME]
                item_options = row[CohubColumns.ITEM_OPTIONS]
                location = row[CohubColumns.LOCATION_NAME]

                if "Hamburg Store IH Germany" != location:
                    continue

                key = (sku, title, item_options)

                if any(word for word in ("Hemming Service",
                                         "Gift Card",
                                         "GESCHENKGUTSCHEIN",
                                         "Return Shipping") if word in key[1]):
                    continue

                try:
                    if key not in shopify_quantity_dict:
                        logging.error("Key '%s' not in Shopify dictionary for row %d",
                                      key, row_number)
                        # TODO: Decide what to do here
                        #return False
                        shopify_expected_quantity = int(row[CohubColumns.PREVIOUS_QUANTITY])
                    else:
                        shopify_expected_quantity = int(shopify_quantity_dict[key])

                    # Sanity checks
                    difference = int(row[CohubColumns.DIFFERENCE])
                    previous_quantity = int(row[CohubColumns.PREVIOUS_QUANTITY])
                    counted_quantity = int(row[CohubColumns.COUNTED_QUANTITY])
                    item_cost = decimal.Decimal(row[CohubColumns.ITEM_COST])
                    value_difference = decimal.Decimal(row[CohubColumns.VALUE_DIFFERENCE])

                except ValueError as e:
                    logging.error("Could not parse value: %s", e)
                    return False

                if difference != counted_quantity - previous_quantity:
                    logging.error("Difference (%s) != previous qty (%s) - counted qty (%s) for row %d",
                                  difference, previous_quantity, counted_quantity, row_number)
                    return False

                if abs(difference * item_cost - value_difference) > decimal.Decimal("0.01"):
                    logging.error("Value difference (%s) != difference (%s) * item cost (%s) for row %d",
                                  value_difference, difference, item_cost, row_number)
                    return False

                # Fill in output row
                output_row = [None] * len(IronHeartColumns)
                output_row[IronHeartColumns.SKU] = sku
                output_row[IronHeartColumns.TITLE] = title
                output_row[IronHeartColumns.OPTION] = item_options
                output_row[IronHeartColumns.EK] = f'{item_cost:.2f}'
                output_row[IronHeartColumns.SOLL_BESTAND] = shopify_expected_quantity
                output_row[IronHeartColumns.IST_BESTAND] = counted_quantity
                output_row[IronHeartColumns.SOLL_WERT] = f'{shopify_expected_quantity * item_cost:.2f}'
                output_row[IronHeartColumns.IST_WERT] = f'{counted_quantity * item_cost:.2f}'
                output_row[IronHeartColumns.IST_BESTAND_MINUS_SOLL_BESTAND] = str(counted_quantity - shopify_expected_quantity)

                writer.writerow(output_row)

        # Move the temporary file to the output file
        os.replace(temporary_path, output_path)

        return True

    except (OSError, csv.Error) as e:
        logging.error("Iron Heart report creation failed: %s", e)
        return False

    finally:
        # If the temporary file is moved it no longer exists.
        # On failure, remove the incomplete temporary file.
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    cli.main()

