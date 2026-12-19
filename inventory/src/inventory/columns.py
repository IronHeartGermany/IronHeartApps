'''
Define the columns in the CSV files.
'''

from enum import IntEnum, auto

class InputSource(IntEnum):
    """ Distinguishes between a CoHub and Shopify input source """
    COHUB = auto()
    SHOPIFY = auto()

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

class CohubColumns(IntEnum):
    """ The column numbers of the CoHub Summary Report"""
    ITEM_NAME = 0
    ITEM_OPTIONS = 1
    BARCODE = 2
    SKU = 3
    PRODUCT_TYPE = 4
    COUNTED_QUANTITY = 5
    PREVIOUS_QUANTITY = 6
    DIFFERENCE = 7
    ITEM_COST = 8
    VALUE_DIFFERENCE = 9
    POTENTIAL_REVENUE = 10
    LOCATION_NAME = 11
    COUNTERS = 12
    PRIORITY = 13
    SHOPIFY_VARIANT_ID = 14
    SHOPIFY_PRODUCT_ID = 15

# Map CoHub summary report header column index to the field name
cohub_header_map = {
    CohubColumns.ITEM_NAME: "Item Name",
    CohubColumns.ITEM_OPTIONS: "Item Options",
    CohubColumns.BARCODE: "Barcode",
    CohubColumns.SKU: "SKU",
    CohubColumns.PRODUCT_TYPE: "Product Type",
    CohubColumns.COUNTED_QUANTITY: "Counted Quantity",
    CohubColumns.PREVIOUS_QUANTITY: "Previous Quantity",
    CohubColumns.DIFFERENCE: "Difference",
    CohubColumns.ITEM_COST: "Item Cost",
    CohubColumns.VALUE_DIFFERENCE: "Value Difference",
    CohubColumns.POTENTIAL_REVENUE: "Potential Revenue",
    CohubColumns.LOCATION_NAME: "Location Name",
    CohubColumns.COUNTERS: "Counters",
    CohubColumns.PRIORITY: "Priority",
    CohubColumns.SHOPIFY_VARIANT_ID: "Shopify Variant ID",
    CohubColumns.SHOPIFY_PRODUCT_ID: "Shopify Product ID",
}

class QuantityComparisonColumns(IntEnum):
    """ The column number for comparing CoHub and Shopify Quantities """
    SKU = 0
    TITLE = 1
    OPTION = 2
    EXPECTED_QUANTITY_COHUB = 3
    EXPECTED_QUANTITY_SHOPIFY = 4

quantity_comparison_header = {
    QuantityComparisonColumns.TITLE: "Title",
    QuantityComparisonColumns.OPTION: "Option",
    QuantityComparisonColumns.SKU: "SKU",
    QuantityComparisonColumns.EXPECTED_QUANTITY_COHUB: "Expected Qty CoHub",
    QuantityComparisonColumns.EXPECTED_QUANTITY_SHOPIFY: "Expected Qty Shopify"
}

class IronHeartColumns(IntEnum):
    """ The column number for the Iron Heart report given to the Finanzamt """
    SKU = 0
    TITLE = 1
    OPTION = 2
    EK = 3
    SOLL_BESTAND = 4
    IST_BESTAND = 5
    SOLL_WERT = 6
    IST_WERT = 7
    IST_BESTAND_MINUS_SOLL_BESTAND = 8

# Map the Iron Heart report column index to the field name
iron_heart_header = {
    IronHeartColumns.SKU: "SKU",
    IronHeartColumns.TITLE: "Title",
    IronHeartColumns.OPTION: "Option",
    IronHeartColumns.EK: "EK (Euro)",
    IronHeartColumns.SOLL_BESTAND: "Soll Bestand",
    IronHeartColumns.IST_BESTAND: "Ist Bestand",
    IronHeartColumns.SOLL_WERT: "Soll Wert (Euro)",
    IronHeartColumns.IST_WERT: "Ist Wert (Euro)",
    IronHeartColumns.IST_BESTAND_MINUS_SOLL_BESTAND: "Ist Bestand - Soll Bestand",
}