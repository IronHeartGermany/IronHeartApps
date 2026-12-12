"""
Utilities for CSV files
"""

import logging

def validate_header(header: list[str], header_columns, header_map) -> bool:
    """ Validate the header in the CSV file """

    # Validate header length
    header_length = len(header)
    expected_header_length = len(header_columns)
    if header_length != expected_header_length:
        logging.error("Observed %s header columns but expected %s header columns",
                      len(header),
                      expected_header_length)
        return False

    # Validate each entry in the header
    for column in range(header_length):
        expected_title = header_map[column]
        if header[column] != expected_title:
            logging.error("Observed header field %s in column %d but expected %s",
                          header[column], column, expected_title)
            return False

    return True


def validate_row(row_number: int, header_length: int, row: list[str]):
    """
    Validate a row in the CSV file by checking if row length is same as header length
    """

    row_length = len(row)

    if row_length != header_length:
        logging.error("Header has length %d but row %d has length %d",
                      header_length, row_number, row_length)
        return False

    return True