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
import os
from pathlib import Path
import sys
import tempfile

import click

from .columns import inventory_header_map, InventoryColumns
from . import csv_utilities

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

            output_header = [inventory_header_map[InventoryColumns.TITLE],
                             inventory_header_map[InventoryColumns.OPTION1_VALUE],
                             inventory_header_map[InventoryColumns.SKU],
                             inventory_header_map[InventoryColumns.UNAVAILABLE],
                             inventory_header_map[InventoryColumns.COMMITTED],
                             inventory_header_map[InventoryColumns.AVAILABLE],
                             inventory_header_map[InventoryColumns.ON_HAND_CURRENT],
                             "Reason"]
            writer.writerow(output_header)

            for row_number, row in enumerate(reader, start=2):
                if not csv_utilities.validate_row(row_number, len(header), row):
                    logging.error("Row validation failed for row %d", row_number)
                    return False

                if row[InventoryColumns.LOCATION] != 'Hamburg Store IH Germany':
                    continue

                if row[InventoryColumns.AVAILABLE] == 'not stocked':
                    continue

                unavailable = int(row[InventoryColumns.UNAVAILABLE])
                committed = int(row[InventoryColumns.COMMITTED])
                available = int(row[InventoryColumns.AVAILABLE])
                on_hand = int(row[InventoryColumns.ON_HAND_CURRENT])

                reason = None
                if committed != 0:
                    reason = "Committed not 0"
                elif available < 0:
                    reason = "Available negative"
                elif on_hand != available + committed + unavailable:
                    reason = "On Hand incorrect"
                else:
                    continue


                if reason is not None:
                    output_row = [row[InventoryColumns.TITLE],
                                  row[InventoryColumns.OPTION1_VALUE],
                                  row[InventoryColumns.SKU],
                                  row[InventoryColumns.UNAVAILABLE],
                                  row[InventoryColumns.COMMITTED],
                                  row[InventoryColumns.AVAILABLE],
                                  row[InventoryColumns.ON_HAND_CURRENT],
                                  reason]
                    writer.writerow(output_row)

        # Move the temporary file to the output file
        os.replace(temporary_path, output_path)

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
