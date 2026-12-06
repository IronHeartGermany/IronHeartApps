"""
Validate the inventory file.

Run after the inventory is complete and CoHub has updated the shopify inventory.

Shopify has three quantity fields
  - Committed: Claimed by unfulfilled orders or reserved in draft orders
  - Available: Ready to be sold at sales location
  - Unavailable: Damaged or held back
  - On Hand: Every physical unit at the sales location
  The quantities are related according to On Hand = Committed + Available + Unavailable

Before the Inventory takes place, all orders should have been fulfilled.  Failure
to do so, together with not counting these unfulfilled orders, could lead to an
On Hand (Available + Committed) quantity that is lower than expected.  When
CoHub then updates the Available quantities for such orders, it will be negative.

The following fields are checked in order to ensure that the state of the inventory
file is valid.
  - Committed quantity: This should be 0
  - Available quantity: This should be non-negative

The following sanity check is performed
  - On Hand = Available + Committed + Unavailable
"""

import csv
import logging
from pathlib import Path
import sys
import tempfile

from .columns import inventory_header_map, InventoryColumns
from . import csv_utilities

import click

@click.command()
@click.option('--input-file',
              required=True,
              type=click.Path(exists=True),
              help="Inventory CSV file.")
@click.option('--output-file', required=True, help="Output CSV file.")
def cli(input_file, output_file):
    """Main function"""

    logging.basicConfig(level=logging.INFO)

    if validate_inventory(input_file, output_file):
        logging.info("Validation successful")
    else:
        logging.critical("Validation failed")
        sys.exit(1)

def validate_inventory(input_file: str, output_file: str) -> bool:
    """Validate the quantities in the Inventory"""

    if Path(input_file).resolve() == Path(output_file).resolve():
        logging.error("Input and output files identical: %s", input_file)
        return False

   # Read the input CSV and write the output CSV
    output_path = Path(output_file)
    temporary_path = None
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with (open(input_file, 'r', encoding='utf-8', newline="") as f_input,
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
            reader = csv.reader(f_input)
            writer = csv.writer(f_output)

           # Get header.  An exception indicates it's empty.
            try:
                header = next(reader)
            except StopIteration as e:
                logging.error("Error getting header: %s", e)
                return False

            # Validate header
            if not csv_utilities.validate_header(header, InventoryColumns, inventory_header_map):
                logging.error("Header validation failed")
                return False

            logging.info("----> here")

###########

        #     # Read and write the header
        #     header_row = next(reader)
        #     writer.writerow(csv_utilities.create_header(header_row))

        #     # Parse each line of the input
        #     for row_number, row in enumerate(reader, start=2):
        #         new_row = csv_utilities.create_row_with_codes(row_number, row)
        #         if new_row is None:
        #             logging.error("Adding codes failed")
        #             return False
        #         writer.writerow(new_row)

        # #

        # # Compare input and output files
        # if not compare_inventory(input_file, temporary_path):
        #     logging.error("Comparison of input file (%s) and output file (%s) failed",
        #                   input_file, output_file)
        #     return False

        # # Move the temporary file to the output file
        # os.replace(temporary_path, output_path)

        return True

    except (OSError, csv.Error, StopIteration, FileNotFoundError) as e:
        logging.error("Inventory validation failed: %s", e)
        return False

    finally:
        # If the temporary file is moved it no longer exists.
        # On failure, remove the incomplete temporary file.
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    cli.main()
