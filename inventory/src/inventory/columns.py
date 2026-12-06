'''
Define the columns in the CSV files.
'''

from enum import IntEnum

class InventoryColumns(IntEnum):
    """ The column numbers of the Shopify Inventory report"""
    HANDLE = 0
    TITLE = 1
    OPTION1_NAME = 2
    OPTION1_VALUE = 3
    OPTION2_NAME = 4
    OPTION2_VALUE = 5
    OPTION3_NAME = 6
    OPTION3_VALUE = 7
    SKU = 8
    HS_CODE = 9
    COO = 10
    LOCATION = 11
    BIN_NAME = 12
    INCOMING = 13
    UNAVAILABLE = 14
    COMMITTED = 15
    AVAILABLE = 16
    ON_HAND_CURRENT = 17
    ON_HAND_NEW = 18
    VARIANT_PACKED_LENGTH = 19
    VARIANT_PACKED_WIDTH = 20
    VARIANT_PACKED_HEIGHT = 21
    VARIANT_PACKED_DIMENSION_UNIT = 22

# Map Shopify Inventory header column index to the field name
inventory_header_map: dict[int, str] = {
    InventoryColumns.HANDLE: "Handle",
    InventoryColumns.TITLE: "Title",
    InventoryColumns.OPTION1_NAME: "Option1 Name",
    InventoryColumns.OPTION1_VALUE: "Option1 Value",
    InventoryColumns.OPTION2_NAME: "Option2 Name",
    InventoryColumns.OPTION2_VALUE: "Option2 Value",
    InventoryColumns.OPTION3_NAME: "Option3 Name",
    InventoryColumns.OPTION3_VALUE: "Option3 Value",
    InventoryColumns.SKU: "SKU",
    InventoryColumns.HS_CODE: "HS Code",
    InventoryColumns.COO: "COO",
    InventoryColumns.LOCATION: "Location",
    InventoryColumns.BIN_NAME: "Bin name",
    InventoryColumns.INCOMING: "Incoming (not editable)",
    InventoryColumns.UNAVAILABLE: "Unavailable (not editable)",
    InventoryColumns.COMMITTED: "Committed (not editable)",
    InventoryColumns.AVAILABLE: "Available (not editable)",
    InventoryColumns.ON_HAND_CURRENT: "On hand (current)",
    InventoryColumns.ON_HAND_NEW: "On hand (new)",
    InventoryColumns.VARIANT_PACKED_LENGTH: "Variant Packed Length",
    InventoryColumns.VARIANT_PACKED_WIDTH: "Variant Packed Width",
    InventoryColumns.VARIANT_PACKED_HEIGHT: "Variant Packed Height",
    InventoryColumns.VARIANT_PACKED_DIMENSION_UNIT: "Variant Packed Dimension Unit",
}