"""
Test the HS Codes for Iron Heart products.
"""

import pytest

from hs_coo_codes.hs_codes import ProductCategory
from hs_coo_codes.hs_codes_for_ih import get_hs_code_for_ih


# One real (SKU, title) pair per branch, taken from the inventory export.
# Titles are passed as they appear in Shopify; the test lowercases them like create_row_with_codes.
IH_CASES = [
    # Bags
    ("IHE-37-IND", "IHE-37-IND - 21oz Denim Waist Bag - Indigo", ProductCategory.COTTON_TOTE_BAG),
    ("IHE-49-IND", "IHE-49-IND - 25oz Selvedge Denim Tote Bag - Indigo", ProductCategory.COTTON_TOTE_BAG),
    # Duffles and holdalls are travelling bags in GB
    ("IHE-50-BLK", "IHE-50-BLK - 21oz Denim Duffle Bag - Superblack", ProductCategory.COTTON_TRAVEL_BAG),
    ("IHE-24-BLK", "IHE-24-BLK - 21oz Denim and Buttero Leather Holdall - Superblack",
     ProductCategory.COTTON_TRAVEL_BAG),
    ("IHE-45-BLK", "IHE-45-BLK - Diamond Stitched Leather Waist Bag - Black",
     ProductCategory.LEATHER_WAIST_BAG),
    # A shoulder bag of messenger/satchel size is a "similar bag", not a handbag
    ("IHE-40-BLK", "IHE-40-BLK - Rectangular Leather Diamond Stitched Shoulder Bag Black",
     ProductCategory.LEATHER_SLING_BAG),
    # Belts
    ("IHB-10-BLK", "IHB-10-BLK - Heavy Duty \"Tochigi\" Leather Belt - Black",
     ProductCategory.LEATHER_BELT),
    # Jeans: tariff denim needs a weft lighter than the warp
    ("IH-634S-142", "IH-634S-142 - 14oz Selvedge Denim Straight Cut Jeans - Indigo",
     ProductCategory.JEANS_BLUE_DENIM),
    ("IH-634S-19L", "IH-634S-19L - 19oz Left Hand Twill Selvedge Denim Straight Cut Jeans - Indigo",
     ProductCategory.JEANS_BLUE_DENIM),
    ("IH-555SBR-14", "IH-555SBR-14 - 14oz Broken Twill Selvedge Denim Super Slim Jeans - Indigo",
     ProductCategory.JEANS_BLUE_DENIM),
    ("IH-634S-A", "IH-634S-A - 21oz Selvedge Denim Straight Cut Jeans (20th Anniversary Edition)",
     ProductCategory.JEANS_BLUE_DENIM),
    # No "denim" in the title, but indigo warp on white weft
    ("IH-666-XHS", "IH-666-XHS - 25oz Slim Straight Cut Jeans - Indigo",
     ProductCategory.JEANS_BLUE_DENIM),
    ("IH-828-IND", "IH-828-IND - 14oz Selvedge Double Knee Work Pants - Indigo",
     ProductCategory.JEANS_BLUE_DENIM),
    # Indigo denim dipped in black dye
    ("IH-634S-142OD", "IH-634S-142OD - 14oz Selvedge Denim Straight Cut Jeans - Indigo Overdyed Black",
     ProductCategory.JEANS_BLACK_DENIM),
    ("IH-888S-21OD", "IH-888S-21OD - 21oz Selvedge Denim Tapered Jeans - Black Overdyed",
     ProductCategory.JEANS_BLACK_DENIM),
    ("IH-777S-14MB", "IH-777S-14MB - 14oz Selvedge Denim Slim Tapered Jeans - Mad Black",
     ProductCategory.JEANS_BLACK_DENIM),
    # Warp and weft the same colour, or a weft darker than the warp
    ("IH-888S-142II", "IH-888S-142II - 14oz Selvedge Denim Medium/High Rise Tapered Jeans - Indigo/Indigo",
     ProductCategory.JEANS_NOT_DENIM),
    # The "II" SKU suffix is enough, even if the title only says "Indigo"
    ("IH-555S-14II", "IH-555S-14II - 14oz Selvedge Denim Super Slim Cut Jeans - Indigo",
     ProductCategory.JEANS_NOT_DENIM),
    ("IH-634S-142BB", "IH-634S-142BB - 14oz Selvedge Denim Straight Cut Jeans - Black/Black",
     ProductCategory.JEANS_NOT_DENIM),
    ("IH-555S-SBG", "IH-555S-SBG - 21oz Selvedge Denim Slim Cut Jeans - Superblack (Fades To Grey)",
     ProductCategory.JEANS_NOT_DENIM),
    ("IH-634S-SB", "IH-634S-SB - 21oz Selvedge Denim Straight Cut - Superblack Non-Fade",
     ProductCategory.JEANS_NOT_DENIM),
    ("IH-888S-142IB", "IH-888S-142IB - 14oz Selvedge Denim Medium/High Rise Tapered Jeans - Indigo/Black",
     ProductCategory.JEANS_NOT_DENIM),
    # Not a denim weave
    ("IH-634-WT", "IH-634-WT - 13.5oz Cotton Twill Straight Cut Jeans - White",
     ProductCategory.JEANS_NOT_DENIM),
    ("IH-634D", "IH-634D - 17oz Duck Straight Cut Jeans - Brown", ProductCategory.JEANS_NOT_DENIM),
    ("IH-555-PIQ", "IH-555-PIQ - 14oz Cotton Piqué Super Slim Cut Jeans - Ecru",
     ProductCategory.JEANS_NOT_DENIM),
    # Wabash has warp and weft of the same colour; painter's pants are not jeans
    ("IH-814-IND", "IH-814-IND - 12oz Wabash Painter's Pants - Indigo",
     ProductCategory.COTTON_TROUSERS),
    ("IH-819-BLK", "IH-819-BLK - 12oz Wabash Double Knee Overalls - Black",
     ProductCategory.COTTON_OVERALLS_NOT_DENIM),
    # Other bottoms
    ("IH-720-IVO", "IH-720-IVO - Whipcord Chino Pants Ivory", ProductCategory.COTTON_TROUSERS),
    ("IH-725-KHA", "IH-725-KHA - 11oz West Point Chino Shorts - Khaki",
     ProductCategory.COTTON_SHORTS),
    # SS27: baker pants are not denim, even in indigo
    ("IH-756-IND", "IH-756-IND - SS27 - 10oz Wabash Baker Pants - Indigo",
     ProductCategory.COTTON_TROUSERS),
    ("IH-757-TIG", "IH-757-TIG - SS27 - 6oz Cotton Ripstop Camouflage Cargo Pants - Tiger Stripe",
     ProductCategory.COTTON_TROUSERS),
    ("IH-759-GRN", "IH-759-GRN - SS27 - 10oz Back Sateen Baker Shorts - Army Green",
     ProductCategory.COTTON_SHORTS),
    ("IH-760-KHA", "IH-760-KHA - SS27 - 8oz Garment Dyed Shorts - Khaki",
     ProductCategory.COTTON_SHORTS),
    ("IH-761-MOC", "IH-761-MOC - SS27 - 6oz Cotton Ripstop Shorts - Mocha",
     ProductCategory.COTTON_SHORTS),
    ("IH-805-IND", "IH-805-IND - 21oz Selvedge Denim Double Knee Overalls - Indigo",
     ProductCategory.COTTON_OVERALLS_DENIM),
    ("IH-X-IF-01", "IH-X-IF-01 - Iron Heart x Indigofera Friendship Blanket",
     ProductCategory.WOOL_BLANKET),
    # IH-526 is a jacket model, not whipcord trousers (bug 2)
    ("IH-526-ODG", "IH-526-ODG - 12oz Whipcord Type III Jacket - Olive Drab Green",
     ProductCategory.COTTON_JACKET_OTHER),
    ("IH-526J-142IB", "IH-526J-142IB - 14oz Selvedge Denim Modified Type III Jacket - Indigo/Black",
     ProductCategory.COTTON_JACKET_OTHER),
    ("IH-526SVOD", "IH-526SVOD - 21oz Selvedge Denim Modified Type III Vest Overdyed Black",
     ProductCategory.COTTON_VEST),
    ("IH-101J-SR", "IH-101J-SR - 18oz Selvedge Denim Storm Rider Jacket - Indigo",
     ProductCategory.COTTON_JACKET_BLUE_DENIM),
    # Brass
    ("BRASS-W6", "BRASS-W6 - Wallet Chain with Hook and Rings - Brass",
     ProductCategory.BRASS_CHAIN),
    ("BRASS-W10", "BRASS-W10 - Key Hook with Rings - Brass", ProductCategory.BRASS_KEY_HOOK),
    # Caps
    ("IHC-18-SKR", "IHC-18-SKR - Iron Heart 'Skull Rider' Snapback Cap Black",
     ProductCategory.WOOL_HAT_OTHER),
    # Iron Heart Germany
    ("IHG-081-GRY", "IHG-081-GRY - Cotton Ribbed Beanie - Grey",
     ProductCategory.COTTON_HAT_KNITTED),
    ("IHG-065-ORA-BLK", "IHG-065-ORA-BLK - Iron Heart Small Imabari Towel - Orange/Black",
     ProductCategory.COTTON_TOWEL_SMALL),
    ("IHG-066", "IHG-066 - Large Imabari Towel Black/ Orange", ProductCategory.COTTON_TOWEL_LARGE),
    ("IHG-030-3-WHT", "IHG-030-3-WHT - 3-Pack Iron Heart Boot Socks - White",
     ProductCategory.COTTON_SOCKS),
    ("IHG-067-BLK", "IHG-067-BLK - Buttero Leather Keyring - Black",
     ProductCategory.LEATHER_ARTICLES),
    # Denim strap with chrome hardware is a textile article, not brass
    ("IHG-115", "IHG-115 - 21oz Denim Keychain", ProductCategory.OTHER_TEXTILES),
    ("IHG-056-IND", "IHG-056-IND - 21oz Selvedge Denim Apron - Indigo",
     ProductCategory.COTTON_APRON),
    ("IHG-092", "IHG-092 - 21oz Selvedge Denim Zip-Up Pouch", ProductCategory.COTTON_POUCH),
    ("IHG-097-BLK", "IHG-097-BLK - PrimaLoft® Muffler - Black", ProductCategory.SYNTHETIC_MUFFLER),
    # Jackets
    ("IHJ-139-IND", "IHJ-139-IND - 19oz Selvedge Denim Type II Jacket - Indigo",
     ProductCategory.COTTON_JACKET_BLUE_DENIM),
    ("IHJ-69-KHA", "IHJ-69-KHA - Corduroy Modified Type III Jacket - Khaki",
     ProductCategory.COTTON_JACKET_CORDUROY),
    ("IHJ-128-BLK", "IHJ-128-BLK - Japanese Horsehide Double Motorcycle Jacket - Black",
     ProductCategory.LEATHER_JACKET),
    ("IHJ-131-BLK", "IHJ-131-BLK - CORDURA® Windbreaker - Black", ProductCategory.SYNTHETIC_JACKET),
    # Plain nylon without special water resistance
    ("IHJ-174-BLK", "IHJ-174-BLK - SS27 - Nylon Coach Jacket - Black",
     ProductCategory.SYNTHETIC_JACKET),
    # Parkas have their own GB code; the street parka is nylon with a water resistant finish only
    ("IHJ-102-BLK", "IHJ-102-BLK - Primaloft Street Parka - Black",
     ProductCategory.SYNTHETIC_PARKA),
    # The mountain parka shell is 60% cotton with an eVent membrane
    ("IHJ-138-BLK", "IHJ-138-BLK - PrimaLoft® Gold/Pertex Shield DV Mountain Parka - Black",
     ProductCategory.COTTON_PARKA_WATER_RESISTANT),
    ("IHJ-75-BLK", "IHJ-75-BLK - PrimaLoft® Mountain Parka - Black",
     ProductCategory.COTTON_PARKA_WATER_RESISTANT),
    # Waxed / oiled jackets are not water resistant
    ("IHJ-179-BLK", "IHJ-179-BLK - SS27 - Oiled Weather Drizzler Jacket - Black",
     ProductCategory.COTTON_JACKET_OTHER),
    ("IHJ-180-IND", "IHJ-180-IND - SS27 - 10oz Selvedge Denim Drizzler Jacket - Indigo",
     ProductCategory.COTTON_JACKET_BLUE_DENIM),
    ("IHJ-181-IVO", "IHJ-181-IVO - SS27 - 11oz Piqué Modified Type III Jacket - Ivory",
     ProductCategory.COTTON_JACKET_OTHER),
    # Military: "nylon" must not match any title containing an "n" (bug 1)
    ("IHM-27-OLV", "IHM-27-OLV - Sateen M65 Field Jacket - Olive",
     ProductCategory.COTTON_JACKET_OTHER),
    ("IHM-42-IND", "IHM-42-IND - 16oz Natural Indigo Selvedge Denim M65 Field Jacket",
     ProductCategory.COTTON_JACKET_BLUE_DENIM),
    ("IHM-43-NAV", "IHM-43-NAV - Nylon Type L-2B Flight Jacket - Navy Blue",
     ProductCategory.SYNTHETIC_JACKET),
    ("IHM-49-BLK", "IHM-49-BLK - 21oz Melton Wool M65 Field Jacket - Black",
     ProductCategory.WOOL_JACKET),
    # Patches
    ("IHP-JAPAN", "IHP-JAPAN - Iron Heart Japan Woven Patches",
     ProductCategory.WOVEN_PATCH_SYNTHETIC),
    # Printed
    ("IHPT-2302-WHT", "IHPT-2302-WHT - 7.5oz Printed Loopwheel Crew Neck T-Shirt - White",
     ProductCategory.COTTON_T_SHIRT),
    # Shirts: madras is not napped flannel (bug 5)
    ("IHSH-355-RED", "IHSH-355-RED - 5oz Selvedge Madras Check Western Shirt - Red",
     ProductCategory.COTTON_SHIRT_MULTI_COLOR),
    ("IHSH-232-RED", "IHSH-232-RED - Ultra Heavy Flannel Buffalo Check Western Shirt - Red/Black",
     ProductCategory.COTTON_SHIRT_FLANNEL),
    ("IHSH-21-BLU", "IHSH-21-BLU - 10oz Selvedge Chambray Work Shirt",
     ProductCategory.COTTON_SHIRT_CHAMBRAY),
    ("IHSH-398-CAM", "IHSH-398-CAM - 11oz Corduroy Western Shirt - Camel",
     ProductCategory.COTTON_SHIRT_CORDUROY),
    ("IHSH-292-IND", "IHSH-292-IND - 18oz Vintage Selvedge Denim CPO Shirt - Indigo",
     ProductCategory.COTTON_SHIRT_DENIM),
    ("IHSH-216-NAV", "IHSH-216-NAV - Heavy Moleskin CPO Shirt - Navy",
     ProductCategory.COTTON_SHIRT_SINGLE_COLOR),
    # A cotton/Cordura blend is a cotton shirt, but under 85% cotton
    ("IHSH-478-GRN", "IHSH-478-GRN - SS27 - 7oz Cordura® Short Sleeved Shirt - Army Green",
     ProductCategory.COTTON_SHIRT_BLEND),
    ("IHSH-464-WHT", "IHSH-464-WHT - FW26 - Leather Western Shirt - White",
     ProductCategory.LEATHER_SHIRT),
    # Indigo pique has yarns of different colours; the indigo waffle has one colour
    ("IHSH-470-IND", "IHSH-470-IND - SS27 - 10oz Cotton Pique Western Shirt - Indigo",
     ProductCategory.COTTON_SHIRT_MULTI_COLOR),
    ("IHSH-473-IND", "IHSH-473-IND - SS27 - 5.5oz Cotton Waffle Western Shirt - Indigo",
     ProductCategory.COTTON_SHIRT_SINGLE_COLOR),
    # Silver
    ("IHSI-16", "IHSI-16 - Iron Heart Sterling Silver Button Ring", ProductCategory.SILVER_JEWELRY),
    # Simmons Bilt
    ("IHSB-PR-NAT",
     "IHSB-PR-NAT - Iron Heart X Simmons Bilt Horsehide Western Shirt - The Pale Rider - Natural",
     ProductCategory.LEATHER_SHIRT),
    # Sneakers
    ("IHSN-01-BLK", "IHSN-01-BLK - 21oz Denim Low-Top Sneakers Superblack",
     ProductCategory.NON_ATHLETIC_SNEAKERS),
    # Sweats: sweat shorts are knitted, not woven (bug 6)
    ("IHSW-10-BLK", "IHSW-10-BLK - 14oz Ultra Heavyweight Cotton Zip Up Hoodie Black",
     ProductCategory.COTTON_SWEATSHIRT),
    ("IHSW-50-BLK", "IHSW-50-BLK - Ultra Heavy Cotton Fleece Printed Sweat Shorts – Black",
     ProductCategory.COTTON_SHORTS_KNITTED),
    # Short sleeves, but brushed fleece with a ribbed hem: a sweatshirt, not a T-shirt
    ("IHSW-87-GRY", "IHSW-87-GRY - SS27 - 11oz Short Sleeved Sweater - Heather Grey",
     ProductCategory.COTTON_SWEATSHIRT),
    # Tees
    ("IHT-1610-WHT", "IHT-1610-WHT - 6.5oz Loopwheel Crew Neck T-Shirt (Short)- White",
     ProductCategory.COTTON_T_SHIRT),
    ("IHT-1600-CRM", "IHT-1600-CRM - 11oz Crew Neck T-Shirt - Cream",
     ProductCategory.COTTON_T_SHIRT),
    # Tees long sleeve
    ("IHTB-12-WHT", "IHTB-12-WHT - 11oz Cotton Knit Long-Sleeved Sweater - White Body with Stripes",
     ProductCategory.COTTON_KNITTED_PULLOVER),
    # Thermals
    ("IHTL-1301-IND", "IHTL-1301-IND - Waffle Knit Thermal Long Sleeved Crew Neck - Indigo",
     ProductCategory.COTTON_KNITTED_PULLOVER),
    # Vests
    ("IHV-03-BRN", "IHV-03-BRN - 17oz Cotton Duck Work Vest - Brown", ProductCategory.COTTON_VEST),
    # Lined, with front zipper and pockets: a sleeveless jacket in the US
    ("IHV-46-KHA", "IHV-46-KHA - Whipcord N1 Deck Vest - Khaki", ProductCategory.COTTON_VEST_LINED),
    ("IHV-45-BLK", "IHV-45-BLK - Japanese Steerhide Modified Type III Vest - Black",
     ProductCategory.LEATHER_SHIRT),
    ("IHV-56-SB", "IHV-56-SB - SS27 - 21oz Denim Tracker Vest - Superblack",
     ProductCategory.COTTON_VEST),
    # Wool
    ("IHW-20-RED", "IHW-20-RED - Wool Buffalo Check Bush Jacket - Red",
     ProductCategory.WOOL_JACKET),
]


@pytest.mark.parametrize("sku, title, expected", IH_CASES, ids=[case[0] for case in IH_CASES])
def test_get_hs_code_for_ih(sku, title, expected):
    """ Test that each Iron Heart product gets the expected US HTS code """
    assert get_hs_code_for_ih(sku, title.lower()) == expected


@pytest.mark.parametrize("sku, title", [
    ("DE-TS01-SPR", "DE-TS01-SPR - Heavy Duty T-Shirt - Spruce"),
    ("IHG-999", "IHG-999 - Unknown Iron Heart Germany Product"),
    # A towel of unknown size must be classified by hand
    ("IHG-067", "IHG-067 - Medium Imabari Towel - Black"),
    # An unknown black jean must be classified by hand
    ("IH-634S-NEW", "IH-634S-NEW - 21oz Selvedge Denim Straight Cut Jeans - Black"),
    # Overalls that are neither denim nor Wabash
    ("IH-805-OLV", "IH-805-OLV - 12oz Sateen Double Knee Overalls - Olive"),
])
def test_get_hs_code_for_ih_no_match(sku, title):
    """ Test that products without a matching Iron Heart rule return None """
    assert get_hs_code_for_ih(sku, title.lower()) is None
