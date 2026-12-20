"""
Determine HS Codes for Iron Heart
"""

import logging

from .hs_codes import (ProductCategory,
                       IH_COTTON_TROUSERS,
                       IH_JEANS,
                       IH_OVERALLS,
                       IH_SHORTS,
                       IH_WOOL_BLANKETS
)

from .sku import StartSKU

_IH_SKU_STARTS = {start for start in StartSKU if start.name.startswith("IH_")}


def get_hs_code_for_ih(sku: str, title: str) -> None | ProductCategory:
    """Get the HS Code for Iron Heart"""
    for lookup in _IH_LOOKUPS:
        hs_code = lookup(sku, title)
        if hs_code is not None:
            return hs_code

    if sku.split("-", 1)[0] in _IH_SKU_STARTS:
        logging.error("Could not determine HS Code for Iron Heart for product (SKU=%s title=%s)",
                      sku, title)

    return None


def _get_hs_ih_bags(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Bags"""
    if sku.startswith(StartSKU.IH_BAGS + "-"):
        if any(word in title for word in ("denim duffle bag", "denim and buttero leather holdall")):
            return ProductCategory.COTTON_TRAVEL_BAG
        if any(word in title for word in ("denim tote bag", "denim waist bag", "wabash waist bag",
                                          "whipcord waist bag")):
            return ProductCategory.COTTON_TOTE_BAG
        if "leather waist bag" in title:
            return ProductCategory.LEATHER_WAIST_BAG
        if "leather diamond stitched shoulder bag" in title:
            return ProductCategory.LEATHER_SLING_BAG

    return None


def _get_hs_ih_belts(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Belts"""
    if sku.startswith(StartSKU.IH_BELTS + "-"):
        if "leather" in title:
            return ProductCategory.LEATHER_BELT

    return None


def _get_hs_ih_bottoms(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Bottoms """
    # Iron Heart Jeans
    if sku.startswith(IH_JEANS):
        return _get_hs_ih_jeans(sku, title)

    # Iron Heart Cotton Trousers
    if sku.startswith(IH_COTTON_TROUSERS):
        return ProductCategory.COTTON_TROUSERS

    # Iron Heart Shorts
    if sku.startswith(IH_SHORTS):
        return ProductCategory.COTTON_SHORTS

    # Iron Heart Overalls: Wabash has warp and weft of the same colour, so it is not tariff denim
    if sku.startswith(IH_OVERALLS):
        if "wabash" in title:
            return ProductCategory.COTTON_OVERALLS_NOT_DENIM
        if "denim" in title:
            return ProductCategory.COTTON_OVERALLS_DENIM
        return None

    # Iron Heart Wool Blankets
    if sku.startswith(IH_WOOL_BLANKETS):
        return ProductCategory.WOOL_BLANKET

    # Vests and jackets with format IH-XXXV and IH-XXXJ
    if sku.startswith("IH-"):
        if "vest" in title:
            return ProductCategory.COTTON_VEST
        if any(word in title for word in ("jacket", "type iii")):
            if "denim" in title and not any(
                word in title for word in ("black", "overdye", "white")
            ):
                return ProductCategory.COTTON_JACKET_BLUE_DENIM
            if any(word in title for word in ("super", "overdye", "duck",
                                              "whipcord", "black", "white")):
                return ProductCategory.COTTON_JACKET_OTHER

    return None


def _get_hs_ih_jeans(sku: str, title: str) -> None | ProductCategory:
    """
    Get the US HTS Codes for IH Jeans. Tariff denim needs a weft lighter than the warp,
    e.g. indigo warp on white weft.
    """
    # Not a denim weave ("broken twill" and "left hand twill" are denim, so match "cotton twill")
    if any(word in title for word in ("cotton twill", "duck", "piqué", "pique")):
        return ProductCategory.JEANS_NOT_DENIM
    # Warp and weft the same colour, or a weft darker than the warp
    if any(word in title for word in ("indigo/indigo", "indigo/black", "black/black",
                                      "superblack")) or sku.endswith("II"):
        return ProductCategory.JEANS_NOT_DENIM
    # Indigo denim dipped in black dye after weaving
    if any(word in title for word in ("overdye", "mad black")):
        return ProductCategory.JEANS_BLACK_DENIM
    # Any other black is unknown and must be classified by hand
    if "black" not in title and any(word in title for word in ("denim", "indigo")):
        return ProductCategory.JEANS_BLUE_DENIM

    return None


def _get_hs_ih_brass(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Brass"""
    if sku.startswith(StartSKU.IH_BRASS + "-"):
        if "wallet chain" in title:
            return ProductCategory.BRASS_CHAIN
        if any(word in title for word in ("key hook", "clip")):
            return ProductCategory.BRASS_KEY_HOOK

    return None


def _get_hs_ih_caps(sku: str, _: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Caps"""
    if sku.startswith(StartSKU.IH_CAPS + "-"):
        return ProductCategory.WOOL_HAT_OTHER

    return None


def _get_hs_ih_germany(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Germany"""
    if sku.startswith(StartSKU.IH_GERMANY + "-"):
        if "cotton ribbed beanie" in title:
            return ProductCategory.COTTON_HAT_KNITTED
        if "tote bag" in title:
            return ProductCategory.COTTON_TOTE_BAG
        # Small: 25 x 125 cm, large: 80 x 172 cm (bath towel)
        if "small imabari towel" in title:
            return ProductCategory.COTTON_TOWEL_SMALL
        if "large imabari towel" in title:
            return ProductCategory.COTTON_TOWEL_LARGE
        if "wool ribbed beanie" in title:
            return ProductCategory.WOOL_HAT_KNITTED
        if "bandana" in title:
            return ProductCategory.COTTON_BANDANA_HANDKERCHIEF
        if "mug" in title:
            return ProductCategory.PORCELAIN_MUG
        if sku.startswith(("IHG-030", "IHG-029")):
            return ProductCategory.COTTON_SOCKS
        if "leather keyring" in title:
            return ProductCategory.LEATHER_ARTICLES
        if "denim keychain" in title:
            return ProductCategory.OTHER_TEXTILES
        if any(word in title for word in ("keyring", "keychain")) and ("leather" not in title
                                                                       and "denim" not in title):
            return ProductCategory.KEY_RING
        if any(word in title for word in ("cordovan card holder", "calf folding wallet",
                                          "trucker wallet", "cordovan wallet")):
            return ProductCategory.LEATHER_WALLET
        if "apron" in title:
            return ProductCategory.COTTON_APRON
        if "pouch" in title:
            return ProductCategory.COTTON_POUCH
        if all(word in title for word in ("muffler", "primaloft")):
            return ProductCategory.SYNTHETIC_MUFFLER

    return None


def _get_hs_ih_jackets(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Jackets"""
    if sku.startswith(StartSKU.IH_JACKETS + "-"):
        if any(word in title for word in ("denim", "wabash")):
            if any(word in title for word in ("black", "super", "overdye", "white")):
                return ProductCategory.COTTON_JACKET_OTHER
            return ProductCategory.COTTON_JACKET_BLUE_DENIM
        if any(word in title for word in ("whipcord", "herringbone", "moleskin",
                                          "chino", "duck", "hickory", "kersey",
                                          "canvas", "twill", "piqué", "paraffin",
                                          "oiled cotton", "reversible tanker",
                                          "serge", "ox riders", "drizzler")):
            return ProductCategory.COTTON_JACKET_OTHER
        if "corduroy" in title:
            return ProductCategory.COTTON_JACKET_CORDUROY
        if any(word in title for word in ("horsehide", "steer", "leather")):
            return ProductCategory.LEATHER_JACKET
        # The mountain parka shell is 60% cotton laminated with an eVent membrane, the street parka
        # shell is nylon with a water resistant finish (not a coating, so not water resistant)
        if "mountain parka" in title:
            return ProductCategory.COTTON_PARKA_WATER_RESISTANT
        if "street parka" in title:
            return ProductCategory.SYNTHETIC_PARKA
        if any(word in title for word in ("nylon", "cordura", "quilted rider")):
            return ProductCategory.SYNTHETIC_JACKET

    return None


def _get_hs_ih_military(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Military"""
    if sku.startswith(StartSKU.IH_MILITARY + "-"):
        if "jacket" in title:
            if "denim" in title:
                return ProductCategory.COTTON_JACKET_BLUE_DENIM
            if any(word in title for word in ("sateen",
                                              "oiled cotton",
                                              "whipcord",
                                              "serge",
                                              "duck")) or sku.startswith("IHM-41"):
                return ProductCategory.COTTON_JACKET_OTHER
            if any(word in title for word in ("nylon",)):
                return ProductCategory.SYNTHETIC_JACKET
            if any(word in title for word in ("wool",)):
                return ProductCategory.WOOL_JACKET
        if "field coat" in title:
            return ProductCategory.COTTON_JACKET_OTHER

    return None


def _get_hs_ih_printed(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Printed"""
    if sku.startswith(StartSKU.IH_PRINTED + "-"):
        if "t-shirt" in title:
            return ProductCategory.COTTON_T_SHIRT

    return None


def _get_hs_ih_patches(sku: str, _: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Patches"""
    if sku.startswith(StartSKU.IH_PATCHES + "-"):
        return ProductCategory.WOVEN_PATCH_SYNTHETIC

    return None

def _get_hs_ih_shirts(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Shirts"""
    if sku.startswith(StartSKU.IH_SHIRTS + "-"):
        # 70% cotton / 30% Cordura nylon canvas: under 85% cotton, which matters in Canada
        if "cordura" in title:
            return ProductCategory.COTTON_SHIRT_BLEND
        if any(word in title for word in ("uhf", "flannel", "check")) and "madras" not in title:
            return ProductCategory.COTTON_SHIRT_FLANNEL
        if any(word in title for word in ("chambray", "summer shirt")):
            return ProductCategory.COTTON_SHIRT_CHAMBRAY
        if "corduroy" in title:
            return ProductCategory.COTTON_SHIRT_CORDUROY
        if "denim" in title:
            return ProductCategory.COTTON_SHIRT_DENIM
        if any(word in title for word in ("madras", "double cloth", "ihsh-308-ind",
                                          "hickory", "wabash")):
            return ProductCategory.COTTON_SHIRT_MULTI_COLOR
        if all(word in title for word in ("pique", "indigo")):
            return ProductCategory.COTTON_SHIRT_MULTI_COLOR
        if any(word in title for word in ("serge", "kersey", "whipcord",
                                          "satin", "dobby", "waffle", "fatigue", "twill",
                                          "moleskin", "oxford", "sateen", "ripstop", "duck",
                                          "sashiko", "johnny", "military", "gauze", "mechanic",
                                          "linen", "ihsh-410-blk", "ihsh-424-ind")):
            return ProductCategory.COTTON_SHIRT_SINGLE_COLOR
        if "micro fleece" in title:
            return ProductCategory.SYNTHETIC_SHIRT
        if "leather" in title:
            return ProductCategory.LEATHER_SHIRT

    return None


def _get_hs_ih_silver(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Silver"""
    if sku.startswith(StartSKU.IH_SILVER + "-"):
        if any(word in title for word in ("ring", "pendant", "bangle", "chain")):
            return ProductCategory.SILVER_JEWELRY

    return None


def _get_hs_ih_simmons_bilt(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Simmons Bilt"""
    if sku.startswith(StartSKU.IH_SIMMONS_BILT + "-"):
        if "jacket" in title:
            if "horsehide" in title:
                return ProductCategory.LEATHER_JACKET
        if "shirt" in title:
            if any(word in title for word in ("horsehide", "deerskin")):
                return ProductCategory.LEATHER_SHIRT

    return None


def _get_hs_ih_sneakers(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Sneakers"""
    if sku.startswith(StartSKU.IH_SNEAKERS + "-"):
        if "denim" in title:
            return ProductCategory.NON_ATHLETIC_SNEAKERS

    return None


def _get_hs_ih_sweats(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Sweats"""
    if sku.startswith(StartSKU.IH_SWEATS + "-"):
        # The short sleeved sweater is brushed fleece with a ribbed hem: a sweatshirt, because
        # T-shirts of heading 6109 cannot be napped
        if any(word in title for word in ("hoodie", "crew neck sweat", "award sweater",
                                          "zip up sweater", "sweater jacket",
                                          "short sleeved sweater")):
            return ProductCategory.COTTON_SWEATSHIRT
        if "sweat shorts" in title:
            return ProductCategory.COTTON_SHORTS_KNITTED

    return None


def _get_hs_ih_tees(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Tees"""
    if sku.startswith(StartSKU.IH_TEES + "-"):
        if "t-shirt" in title and any(word in title for word in ("6.5oz", "7.5oz", "11oz")):
            return ProductCategory.COTTON_T_SHIRT

    return None


def _get_hs_ih_tees_long_sleeve(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Tees Long Sleeve"""
    if sku.startswith(StartSKU.IH_TEES_LONG_SLEEVE + "-"):
        if "cotton" in title:
            return ProductCategory.COTTON_KNITTED_PULLOVER

    return None


def _get_hs_ih_thermals(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Thermals"""
    if sku.startswith(StartSKU.IH_THERMALS + "-"):
        if any(word in title for word in ("waffle knit", "cotton knit", "11oz")):
            return ProductCategory.COTTON_KNITTED_PULLOVER
        if all(word in title for word in ("loopwheel", "t-shirt")):
            return ProductCategory.COTTON_T_SHIRT

    return None


def _get_hs_ih_vests(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Vests"""
    if sku.startswith(StartSKU.IH_VESTS + "-"):
        # Wool/alpaca lining, front zipper and pockets: a sleeveless jacket in the US (CBP H300624)
        if "n1 deck vest" in title:
            return ProductCategory.COTTON_VEST_LINED
        if any(word in title for word in ("dobby", "duck", "hickory", "whipcord", "superblack", "denim")):
            return ProductCategory.COTTON_VEST
        if "steerhide" in title:
            return ProductCategory.LEATHER_SHIRT
        if "primaloft" in title:
            return ProductCategory.SYNTHETIC_VEST_PADDED

    return None


def _get_hs_ih_wool(sku: str, title: str) -> None | ProductCategory:
    """Get the US HTS Codes for IH Wool"""
    if sku.startswith(StartSKU.IH_WOOL + "-"):
        if "bush jacket" in title:
            return ProductCategory.WOOL_JACKET

    return None


_IH_LOOKUPS = (
    _get_hs_ih_bags,
    _get_hs_ih_belts,
    _get_hs_ih_bottoms,
    _get_hs_ih_brass,
    _get_hs_ih_caps,
    _get_hs_ih_germany,
    _get_hs_ih_jackets,
    _get_hs_ih_military,
    _get_hs_ih_patches,
    _get_hs_ih_printed,
    _get_hs_ih_shirts,
    _get_hs_ih_silver,
    _get_hs_ih_simmons_bilt,
    _get_hs_ih_sneakers,
    _get_hs_ih_sweats,
    _get_hs_ih_tees,
    _get_hs_ih_tees_long_sleeve,
    _get_hs_ih_thermals,
    _get_hs_ih_vests,
    _get_hs_ih_wool,
)
