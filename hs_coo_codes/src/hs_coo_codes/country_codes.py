"""
HS codes per country for each product category
"""

from enum import StrEnum
from typing import NamedTuple

from .hs_codes import ProductCategory


class Country(StrEnum):
    """Countries with their own HS codes (ISO 3166-1 alpha-2)"""
    US = "US"
    GB = "GB"
    CH = "CH"
    NO = "NO"
    CA = "CA"
    AU = "AU"


# Number of digits in each country's HS code
CODE_LENGTHS = {
    Country.US: 10,
    Country.GB: 10,
    Country.CH: 8,
    Country.NO: 8,
    Country.CA: 10,
    Country.AU: 10,
}


class CategoryCodes(NamedTuple):
    """The HS codes of a product category for every country, with the reasons for the choices"""
    description: str
    codes: dict[Country, str | None]
    notes: str = ""


# Every category lists every country. None means no code is uploaded for that country on purpose,
# because the right code depends on a fact the product data does not give (see the notes).
# Shopify then falls back to the 6-digit HS code. This table is the source of the codes;
# references/country_hs_codes.csv is an export of it for review, written by
# "pixi run export-country-codes" (a test checks that the export is up to date).
COUNTRY_CODES: dict[ProductCategory, CategoryCodes] = {
    ProductCategory.JEANS_BLUE_DENIM: CategoryCodes(
        description="Jeans, blue denim (indigo warp, white weft)",
        codes={
            Country.US: "6203424511",
            Country.GB: "6203423100",
            Country.CH: "62034200",
            Country.NO: "62034209",
            Country.CA: "6203420041",
            Country.AU: "6203420002",
        },
    ),
    ProductCategory.JEANS_BLACK_DENIM: CategoryCodes(
        description="Jeans, indigo denim overdyed black (Mad Black, Indigo Overdyed Black)",
        codes={
            Country.US: "6203424518",
            Country.GB: "6203423100",
            Country.CH: "62034200",
            Country.NO: "62034209",
            Country.CA: "6203420041",
            Country.AU: "6203420002",
        },
        notes="Woven as indigo warp on white weft, then piece-dyed black: classified as denim (GB "
              "'of denim', CA 'denim'). Duty is the same as the non-denim line in GB and CA, only "
              "the statistical suffix differs",
    ),
    ProductCategory.JEANS_NOT_DENIM: CategoryCodes(
        description="Jeans, not tariff denim (Indigo/Indigo, Black/Black, Superblack, "
                    "Indigo/Black, white twill, duck, pique)",
        codes={
            Country.US: "6203424518",
            Country.GB: "6203423500",
            Country.CH: "62034200",
            Country.NO: "62034209",
            Country.CA: "6203420061",
            Country.AU: "6203420002",
        },
        notes="Not denim: warp and weft the same colour, or weft darker than warp, or not a denim "
              "weave. US 6203424518, not blue denim 6203424511. AU 6203420002 'jeans' covers "
              "5-pocket jeans of any cotton fabric, which is why these differ from COTTON_TROUSERS "
              "(AU 6203420017)",
    ),
    ProductCategory.COTTON_TROUSERS: CategoryCodes(
        description="Other trousers (chinos, baker, cargo), cotton",
        codes={
            Country.US: "6203424518",
            Country.GB: "6203423500",
            Country.CH: "62034200",
            Country.NO: "62034209",
            Country.CA: "6203420061",
            Country.AU: "6203420017",
        },
    ),
    ProductCategory.COTTON_TROUSERS_CORDUROY: CategoryCodes(
        description="Trousers, cotton corduroy",
        codes={
            Country.US: "6203424506",
            Country.GB: "6203423300",
            Country.CH: "62034200",
            Country.NO: "62034209",
            Country.CA: "6203420061",
            Country.AU: "6203420017",
        },
    ),
    ProductCategory.SYNTHETIC_WOVEN_TROUSERS: CategoryCodes(
        description="Trousers, nylon / polyester (woven)",
        codes={
            Country.US: "6203439011",
            Country.GB: "6203431900",
            Country.CH: "62034300",
            Country.NO: "62034309",
            Country.CA: "6203430010",
            Country.AU: "6203430027",
        },
    ),
    ProductCategory.COTTON_SHORTS: CategoryCodes(
        description="Shorts, cotton (woven)",
        codes={
            Country.US: "6203424551",
            Country.GB: "6203429000",
            Country.CH: "62034200",
            Country.NO: "62034201",
            Country.CA: "6203420081",
            Country.AU: "6203420023",
        },
    ),
    ProductCategory.COTTON_OVERALLS_DENIM: CategoryCodes(
        description="Bib overalls, cotton denim (indigo warp, white weft)",
        codes={
            Country.US: "6203422510",
            Country.GB: "6203425900",
            Country.CH: "62034200",
            Country.NO: "62034209",
            Country.CA: "6203420010",
            Country.AU: "6203420025",
        },
        notes="CA: 6203420010 is for denim bib overalls",
    ),
    ProductCategory.COTTON_OVERALLS_NOT_DENIM: CategoryCodes(
        description="Bib overalls, cotton, not tariff denim (Wabash: warp and weft the same "
                    "colour)",
        codes={
            Country.US: "6203422510",
            Country.GB: "6203425900",
            Country.CH: "62034200",
            Country.NO: "62034209",
            Country.CA: "6203420010",
            Country.AU: "6203420025",
        },
        notes="CA: 6203420010, the only overalls suffix ('Bib and brace overalls, of denim'); "
              "there is no other overalls suffix and the trousers suffixes do not fit. Duty is set "
              "by tariff item 6203.42.00 (17%, Free from Japan), the suffix is statistical only",
    ),
    ProductCategory.COTTON_SHIRT_FLANNEL: CategoryCodes(
        description="Cotton shirt, flannel",
        codes={
            Country.US: "6205202047",
            Country.GB: "6205200090",
            Country.CH: "62052000",
            Country.NO: "62052000",
            Country.CA: "6205200010",
            Country.AU: "6205200010",
        },
        notes="CA: 6205200010, all IH woven shirts have a tailored collar and are treated as 85% "
              "or more cotton (otherwise 6205200090). AU: 6205200010 is not business/formal or "
              "industrial (6205200054 / 6205200009)",
    ),
    ProductCategory.COTTON_SHIRT_CHAMBRAY: CategoryCodes(
        description="Cotton shirt, chambray",
        codes={
            Country.US: "6205202051",
            Country.GB: "6205200090",
            Country.CH: "62052000",
            Country.NO: "62052000",
            Country.CA: "6205200010",
            Country.AU: "6205200010",
        },
        notes="CA: 6205200010, all IH woven shirts have a tailored collar and are treated as 85% "
              "or more cotton (otherwise 6205200090). AU: 6205200010 is not business/formal or "
              "industrial (6205200054 / 6205200009)",
    ),
    ProductCategory.COTTON_SHIRT_DENIM: CategoryCodes(
        description="Cotton shirt, denim",
        codes={
            Country.US: "6205202051",
            Country.GB: "6205200090",
            Country.CH: "62052000",
            Country.NO: "62052000",
            Country.CA: "6205200010",
            Country.AU: "6205200010",
        },
        notes="CA: 6205200010, all IH woven shirts have a tailored collar and are treated as 85% "
              "or more cotton (otherwise 6205200090). AU: 6205200010 is not business/formal or "
              "industrial (6205200054 / 6205200009)",
    ),
    ProductCategory.COTTON_SHIRT_MULTI_COLOR: CategoryCodes(
        description="Cotton shirt, yarns of different colours",
        codes={
            Country.US: "6205202051",
            Country.GB: "6205200090",
            Country.CH: "62052000",
            Country.NO: "62052000",
            Country.CA: "6205200010",
            Country.AU: "6205200010",
        },
        notes="CA: 6205200010, all IH woven shirts have a tailored collar and are treated as 85% "
              "or more cotton (otherwise 6205200090). AU: 6205200010 is not business/formal or "
              "industrial (6205200054 / 6205200009)",
    ),
    ProductCategory.COTTON_SHIRT_BLEND: CategoryCodes(
        description="Cotton shirt, single colour, less than 85% cotton (cotton/Cordura nylon)",
        codes={
            Country.US: "6205202067",
            Country.GB: "6205200090",
            Country.CH: "62052000",
            Country.NO: "62052000",
            Country.CA: "6205200090",
            Country.AU: "6205200010",
        },
        notes="Of cotton because cotton is the chief fibre (70%). CA: 6205200090 other shirts, "
              "because 6205200010 needs 85% or more cotton; same duty (17%, Free from Japan). "
              "Other countries as COTTON_SHIRT_SINGLE_COLOR",
    ),
    ProductCategory.COTTON_SHIRT_SINGLE_COLOR: CategoryCodes(
        description="Cotton shirt, single colour",
        codes={
            Country.US: "6205202067",
            Country.GB: "6205200090",
            Country.CH: "62052000",
            Country.NO: "62052000",
            Country.CA: "6205200010",
            Country.AU: "6205200010",
        },
        notes="CA: 6205200010, all IH woven shirts have a tailored collar and are treated as 85% "
              "or more cotton (otherwise 6205200090). AU: 6205200010 is not business/formal or "
              "industrial (6205200054 / 6205200009)",
    ),
    ProductCategory.COTTON_SHIRT_CORDUROY: CategoryCodes(
        description="Cotton shirt, corduroy",
        codes={
            Country.US: "6205202036",
            Country.GB: "6205200090",
            Country.CH: "62052000",
            Country.NO: "62052000",
            Country.CA: "6205200010",
            Country.AU: "6205200010",
        },
        notes="CA: 6205200010, all IH woven shirts have a tailored collar and are treated as 85% "
              "or more cotton (otherwise 6205200090). AU: 6205200010 is not business/formal or "
              "industrial (6205200054 / 6205200009)",
    ),
    ProductCategory.WOOL_SHIRT: CategoryCodes(
        description="Wool shirt",
        codes={
            Country.US: "6205900710",
            Country.GB: "6205908010",
            Country.CH: "62059000",
            Country.NO: "62059000",
            Country.CA: "6205901000",
            Country.AU: "6205900070",
        },
    ),
    ProductCategory.SYNTHETIC_SWIMSHORTS: CategoryCodes(
        description="Swim shorts, polyester",
        codes={
            Country.US: "6211111010",
            Country.GB: "6211110000",
            Country.CH: "62111100",
            Country.NO: "62111100",
            Country.CA: "6211110000",
            Country.AU: "6211110015",
        },
    ),
    ProductCategory.COTTON_WOVEN_BOXERS: CategoryCodes(
        description="Boxer shorts, cotton (woven)",
        codes={
            Country.US: "6207110000",
            Country.GB: "6207110000",
            Country.CH: "62071100",
            Country.NO: "62071100",
            Country.CA: "6207110000",
            Country.AU: "6207110029",
        },
    ),
    ProductCategory.COTTON_JACKET_BLUE_DENIM: CategoryCodes(
        description="Cotton jacket, blue denim",
        codes={
            Country.US: "6201308031",
            Country.GB: "6201301099",
            Country.CH: "62013000",
            Country.NO: "62013000",
            Country.CA: "6201309000",
            Country.AU: "6201300003",
        },
        notes="GB: 6201301099, 1 kg or less for all sizes (over 1 kg is 6201309099, same duty: "
              "12%, 0% from Japan)",
    ),
    ProductCategory.COTTON_JACKET_OTHER: CategoryCodes(
        description="Cotton jacket, other",
        codes={
            Country.US: "6201308051",
            Country.GB: "6201301099",
            Country.CH: "62013000",
            Country.NO: "62013000",
            Country.CA: "6201309000",
            Country.AU: "6201300003",
        },
        notes="GB: 6201301099, 1 kg or less for all sizes (over 1 kg is 6201309099, same duty: "
              "12%, 0% from Japan)",
    ),
    ProductCategory.COTTON_JACKET_CORDUROY: CategoryCodes(
        description="Cotton jacket, corduroy",
        codes={
            Country.US: "6201308021",
            Country.GB: "6201301099",
            Country.CH: "62013000",
            Country.NO: "62013000",
            Country.CA: "6201309000",
            Country.AU: "6201300003",
        },
        notes="GB: 6201301099, 1 kg or less for all sizes (over 1 kg is 6201309099, same duty: "
              "12%, 0% from Japan)",
    ),
    ProductCategory.COTTON_JACKET_WATER_RESISTANT: CategoryCodes(
        description="Cotton jacket, water resistant",
        codes={
            Country.US: "6201307000",
            Country.GB: "6201301099",
            Country.CH: "62013000",
            Country.NO: "62013000",
            Country.CA: "6201309000",
            Country.AU: "6201300003",
        },
        notes="GB: 6201301099, 1 kg or less for all sizes (over 1 kg is 6201309099, same duty: "
              "12%, 0% from Japan)",
    ),
    ProductCategory.COTTON_PARKA_WATER_RESISTANT: CategoryCodes(
        description="Parka, cotton shell laminated with a waterproof membrane (PrimaLoft eVent "
                    "Mountain Parka)",
        codes={
            Country.US: "6201307000",
            Country.GB: "6201301011",
            Country.CH: "62013000",
            Country.NO: "62013000",
            Country.CA: "6201309000",
            Country.AU: "6201300003",
        },
        notes="Shell 60% cotton / 40% nylon, so of cotton. US: water resistant from the eVent "
              "laminate; not recreational performance outerwear because the seams are not sealed "
              "(6201304000 if they were, same 6.2%). GB: parkas, 1 kg or less for all sizes (over "
              "1 kg is 6201309011, same duty: 12%, 0% from Japan)",
    ),
    ProductCategory.WOOL_JACKET: CategoryCodes(
        description="Wool jacket",
        codes={
            Country.US: "6201204011",
            Country.GB: "6201200091",
            Country.CH: "62012000",
            Country.NO: "62012000",
            Country.CA: "6201200000",
            Country.AU: "6201200002",
        },
    ),
    ProductCategory.WOOL_OVERCOAT: CategoryCodes(
        description="Wool overcoat",
        codes={
            Country.US: "6201201110",
            Country.GB: "6201200019",
            Country.CH: "62012000",
            Country.NO: "62012000",
            Country.CA: "6201200000",
            Country.AU: "6201200002",
        },
    ),
    ProductCategory.SYNTHETIC_JACKET: CategoryCodes(
        description="Nylon / polyester jacket",
        codes={
            Country.US: "6201407511",
            Country.GB: "6201401090",
            Country.CH: "62014000",
            Country.NO: "62014000",
            Country.CA: "6201409021",
            Country.AU: "6201400004",
        },
        notes="GB: 6201401090, 1 kg or less for all sizes (over 1 kg is 6201409090, same duty: "
              "12%, 0% from Japan). CA: wind-jacket and similar (waist length, not a ski jacket) "
              "of nylon: coach jackets, L-2B, windbreakers, rider's jackets (Cordura is nylon). "
              "Polyester 6201409022 and other 6201409029 have the same duty: 17%, Free from Japan",
    ),
    ProductCategory.SYNTHETIC_PARKA: CategoryCodes(
        description="Parka, nylon (PrimaLoft Street Parka)",
        codes={
            Country.US: "6201407511",
            Country.GB: "6201401011",
            Country.CH: "62014000",
            Country.NO: "62014000",
            Country.CA: "6201409011",
            Country.AU: "6201400004",
        },
        notes="Shell 100% nylon Supplex with a water resistant finish: a finish is not a rubber or "
              "plastics application, so not water resistant in the US (6201407511, 27.7%). GB: "
              "parkas, 1 kg or less for all sizes (over 1 kg is 6201409011, same duty). CA: "
              "anorak/parka of nylon",
    ),
    ProductCategory.SYNTHETIC_PERFORMANCE_JACKET_WATER_RESISTANT: CategoryCodes(
        description="Performance jacket, nylon / polyester, water resistant",
        codes={
            Country.US: "6201404500",
            Country.GB: "6201401090",
            Country.CH: "62014000",
            Country.NO: "62014000",
            Country.CA: "6201409011",
            Country.AU: "6201400004",
        },
        notes="GB: 6201401090, 1 kg or less for all sizes (over 1 kg is 6201409090, same duty: "
              "12%, 0% from Japan). CA: anorak/ski-jacket of nylon; no rule uses this category "
              "yet. Other fibre 6201409019, wind-jacket nylon 6201409021, polyester 6201409022. "
              "Same duty for all CA choices: 17%, Free from Japan",
    ),
    ProductCategory.SYNTHETIC_PERFORMANCE_JACKET_NOT_WATER_RESISTANT: CategoryCodes(
        description="Performance jacket, nylon / polyester, not water resistant",
        codes={
            Country.US: "6201405011",
            Country.GB: "6201401090",
            Country.CH: "62014000",
            Country.NO: "62014000",
            Country.CA: "6201409011",
            Country.AU: "6201400004",
        },
        notes="GB: 6201401090, 1 kg or less for all sizes (over 1 kg is 6201409090, same duty: "
              "12%, 0% from Japan). CA: anorak/ski-jacket of nylon; no rule uses this category "
              "yet. Other fibre 6201409019, wind-jacket nylon 6201409021, polyester 6201409022. "
              "Same duty for all CA choices: 17%, Free from Japan",
    ),
    ProductCategory.COTTON_PERFORMANCE_JACKET_WATER_RESISTANT: CategoryCodes(
        description="Performance jacket, cotton, water resistant",
        codes={
            Country.US: "6201304000",
            Country.GB: "6201301099",
            Country.CH: "62013000",
            Country.NO: "62013000",
            Country.CA: "6201309000",
            Country.AU: "6201300003",
        },
        notes="GB: 6201301099, 1 kg or less for all sizes (over 1 kg is 6201309099, same duty: "
              "12%, 0% from Japan)",
    ),
    ProductCategory.COTTON_PERFORMANCE_JACKET_OTHER: CategoryCodes(
        description="Performance jacket, cotton, other",
        codes={
            Country.US: "6201305051",
            Country.GB: "6201301099",
            Country.CH: "62013000",
            Country.NO: "62013000",
            Country.CA: "6201309000",
            Country.AU: "6201300003",
        },
        notes="GB: 6201301099, 1 kg or less for all sizes (over 1 kg is 6201309099, same duty: "
              "12%, 0% from Japan)",
    ),
    ProductCategory.SYNTHETIC_PERFORMANCE_JACKET_DOWN: CategoryCodes(
        description="Performance jacket, nylon / polyester, down",
        codes={
            Country.US: "6201402500",
            Country.GB: "6201401090",
            Country.CH: "62014000",
            Country.NO: "62014000",
            Country.CA: "6201409011",
            Country.AU: "6201400004",
        },
        notes="GB: 6201401090, 1 kg or less for all sizes (over 1 kg is 6201409090, same duty: "
              "12%, 0% from Japan). CA: anorak/ski-jacket of nylon; no rule uses this category "
              "yet. Other fibre 6201409019, wind-jacket nylon 6201409021, polyester 6201409022. "
              "Same duty for all CA choices: 17%, Free from Japan",
    ),
    ProductCategory.COTTON_PERFORMANCE_JACKET_DOWN: CategoryCodes(
        description="Performance jacket, cotton, down",
        codes={
            Country.US: "6201303000",
            Country.GB: "6201301099",
            Country.CH: "62013000",
            Country.NO: "62013000",
            Country.CA: "6201309000",
            Country.AU: "6201300003",
        },
        notes="GB: 6201301099, 1 kg or less for all sizes (over 1 kg is 6201309099, same duty: "
              "12%, 0% from Japan)",
    ),
    ProductCategory.SHEEP_JACKET: CategoryCodes(
        description="Jacket lined with real sheepskin / mouton",
        codes={
            Country.US: "4303100060",
            Country.GB: "4303109000",
            Country.CH: "43031000",
            Country.NO: "43031004",
            Country.CA: "4303109030",
            Country.AU: "4303100019",
        },
        notes="CA: a leather (not textile) outer shell is 4303102000",
    ),
    ProductCategory.COTTON_VEST: CategoryCodes(
        description="Vest, cotton, unpadded",
        codes={
            Country.US: "6211329070",
            Country.GB: "6211329000",
            Country.CH: "62113200",
            Country.NO: "62113200",
            Country.CA: "6211320090",
            Country.AU: "6211329052",
        },
    ),
    ProductCategory.COTTON_VEST_LINED: CategoryCodes(
        description="Vest, cotton, lined, with front zipper and pockets (N1 deck vest)",
        codes={
            Country.US: "6201308051",
            Country.GB: "6211329000",
            Country.CH: "62113200",
            Country.NO: "62113200",
            Country.CA: "6211320090",
            Country.AU: "6211329052",
        },
        notes="US: sleeveless jacket of heading 6201 (CBP H300624: lining, pockets, zipper, worn "
              "over other clothing for protection against the weather), 9.4% instead of 8.1% for "
              "vests. Padded sleeveless jackets 6201308010 have the same duty; a pile lining is "
              "not wadding. Other countries: vest codes kept, the Explanatory Notes only name "
              "padded waistcoats",
    ),
    ProductCategory.SYNTHETIC_VEST_UNPADDED: CategoryCodes(
        description="Vest, nylon / polyester, unpadded",
        codes={
            Country.US: "6211339054",
            Country.GB: "6211339000",
            Country.CH: "62113300",
            Country.NO: "62113300",
            Country.CA: "6211330090",
            Country.AU: "6211339004",
        },
    ),
    ProductCategory.SYNTHETIC_VEST_PADDED: CategoryCodes(
        description="Padded vest, nylon / polyester",
        codes={
            Country.US: "6201406020",
            Country.GB: "6201401090",
            Country.CH: "62014000",
            Country.NO: "62014000",
            Country.CA: "6201409021",
            Country.AU: "6201400004",
        },
        notes="GB: 6201401090, a vest weighs under 1 kg. CA: similar article of nylon (PrimaLoft "
              "quilted vest). Polyester 6201409022 and other 6201409029 have the same duty: 17%, "
              "Free from Japan",
    ),
    ProductCategory.SYNTHETIC_KNITTED_TROUSERS: CategoryCodes(
        description="Trousers, nylon / polyester (knitted)",
        codes={
            Country.US: "6103431520",
            Country.GB: "6103430000",
            Country.CH: "61034300",
            Country.NO: "61034300",
            Country.CA: "6103430012",
            Country.AU: "6103430032",
        },
        notes="CA: brushed or fleeced trousers are 6103430011",
    ),
    ProductCategory.SYNTHETIC_UNDERWEAR: CategoryCodes(
        description="Underpants / boxer briefs, man-made fibres (knitted)",
        codes={
            Country.US: "6107120010",
            Country.GB: "6107120000",
            Country.CH: "61071200",
            Country.NO: "61071200",
            Country.CA: "6107120090",
            Country.AU: "6107120031",
        },
        notes="CA: 6107120090 is for modal (BN3TH); polyester is 6107120010",
    ),
    ProductCategory.COTTON_SWEATPANTS: CategoryCodes(
        description="Sweatpants, cotton (knitted)",
        codes={
            Country.US: "6103421020",
            Country.GB: "6103420000",
            Country.CH: "61034200",
            Country.NO: "61034200",
            Country.CA: "6103420010",
            Country.AU: "6103420011",
        },
    ),
    ProductCategory.COTTON_SHORTS_KNITTED: CategoryCodes(
        description="Shorts, cotton (knitted, incl. sweat shorts)",
        codes={
            Country.US: "6103421050",
            Country.GB: "6103420000",
            Country.CH: "61034200",
            Country.NO: "61034200",
            Country.CA: "6103420010",
            Country.AU: "6103420015",
        },
    ),
    ProductCategory.COTTON_KNITTED_PULLOVER: CategoryCodes(
        description="Cotton knitted pullover / long-sleeve tee",
        codes={
            Country.US: "6110202069",
            Country.GB: "6110209100",
            Country.CH: "61102000",
            Country.NO: "61102000",
            Country.CA: "6110200091",
            Country.AU: "6110200057",
        },
        notes="CA: 6110200091 is not brushed and without spandex; brushed or fleeced 6110200011, "
              "containing spandex 6110200021",
    ),
    ProductCategory.SYNTHETIC_SHIRT: CategoryCodes(
        description="Knitted shirt, nylon / polyester",
        codes={
            Country.US: "6105202010",
            Country.GB: "6105201000",
            Country.CH: "61052000",
            Country.NO: "61052000",
            Country.CA: "6105200010",
            Country.AU: "6105200004",
        },
        notes="CA: with tailored collar, of polyesters (micro fleece CPO shirt). Other polyester "
              "6105200030, other man-made fibres 6105200090, same duty: 18%, Free from Japan",
    ),
    ProductCategory.COTTON_T_SHIRT: CategoryCodes(
        description="Cotton T-shirt",
        codes={
            Country.US: "6109100012",
            Country.GB: "6109100010",
            Country.CH: "61091000",
            Country.NO: "61091000",
            Country.CA: "6109100012",
            Country.AU: "6109100005",
        },
    ),
    ProductCategory.COTTON_T_SHIRT_WHITE: CategoryCodes(
        description="Cotton T-shirt, plain all-white",
        codes={
            Country.US: "6109100004",
            Country.GB: "6109100010",
            Country.CH: "61091000",
            Country.NO: "61091000",
            Country.CA: "6109100011",
            Country.AU: "6109100005",
        },
    ),
    ProductCategory.COTTON_SWEATSHIRT: CategoryCodes(
        description="Cotton sweatshirt / hoodie",
        codes={
            Country.US: "6110202041",
            Country.GB: "6110209100",
            Country.CH: "61102000",
            Country.NO: "61102000",
            Country.CA: "6110200011",
            Country.AU: "6110200050",
        },
        notes="CA: brushed or fleeced, men's; IH loopwheel sweats have a fleece lining and the "
              "other brands' hoodies and crew sweats are fleece-backed. Not brushed would be "
              "6110200091, with spandex 6110200021, same duty: 18%, Free from Japan",
    ),
    ProductCategory.WOOL_SWEATER_COARSE_KNIT: CategoryCodes(
        description="Wool knitted jumper, coarse knit",
        codes={
            Country.US: "6110110015",
            Country.GB: None,
            Country.CH: "61101100",
            Country.NO: "61101100",
            Country.CA: "6110119050",
            Country.AU: "6110110040",
        },
        notes="GB: blank, no rule uses this category yet. Jerseys and pullovers of at least 50% "
              "wool weighing 600 g or more are 6110111000 (10%), others 6110113000 (12%), 0% from "
              "Japan; full-zip sweaters are not pullovers",
    ),
    ProductCategory.WOOL_SWEATER_FINE_KNIT_FULL_ZIP: CategoryCodes(
        description="Wool knitted sweater, fine knit, full zip (Dehen moto-sweater, moto-hoodie)",
        codes={
            Country.US: "6110110070",
            Country.GB: "6110113000",
            Country.CH: "61101100",
            Country.NO: "61101100",
            Country.CA: "6110119050",
            Country.AU: "6110110040",
        },
        notes="GB: other men's (12%, 0% from Japan). A full-zip garment is not a jersey or "
              "pullover, so the 600 g pullover line does not apply at any weight",
    ),
    ProductCategory.WOOL_PULLOVER_FINE_KNIT_HEAVY: CategoryCodes(
        description="Wool knitted pullover, fine knit, 600 g or more (Dehen 1/4 zip moto-jersey)",
        codes={
            Country.US: "6110110070",
            Country.GB: "6110111000",
            Country.CH: "61101100",
            Country.NO: "61101100",
            Country.CA: "6110119050",
            Country.AU: "6110110040",
        },
        notes="GB: jerseys and pullovers of at least 50% wool weighing 600 g or more per article "
              "(10%, 0% from Japan): 100% worsted wool and heavy in all sizes. Lighter pullovers "
              "are 6110113000 (12%)",
    ),
    ProductCategory.COTTON_CAP: CategoryCodes(
        description="Cotton cap (woven, peaked)",
        codes={
            Country.US: "6505002060",
            Country.GB: "6505003000",
            Country.CH: "65050000",
            Country.NO: "65050000",
            Country.CA: "6505004000",
            Country.AU: "6505009044",
        },
    ),
    ProductCategory.SYNTHETIC_CAP: CategoryCodes(
        description="Polyester / nylon cap (woven, peaked)",
        codes={
            Country.US: "6505008090",
            Country.GB: "6505003000",
            Country.CH: "65050000",
            Country.NO: "65050000",
            Country.CA: "6505004000",
            Country.AU: "6505009044",
        },
    ),
    ProductCategory.COTTON_HAT_KNITTED: CategoryCodes(
        description="Cotton beanie (knitted)",
        codes={
            Country.US: "6505001540",
            Country.GB: "6505009090",
            Country.CH: "65050000",
            Country.NO: "65050000",
            Country.CA: "6505004000",
            Country.AU: "6505009044",
        },
    ),
    ProductCategory.WOOL_HAT_KNITTED: CategoryCodes(
        description="Wool hat (knitted)",
        codes={
            Country.US: "6505003090",
            Country.GB: "6505009090",
            Country.CH: "65050000",
            Country.NO: "65050000",
            Country.CA: "6505004000",
            Country.AU: "6505009044",
        },
    ),
    ProductCategory.WOOL_HAT_OTHER: CategoryCodes(
        description="Wool cap (not knitted, peaked)",
        codes={
            Country.US: "6505004090",
            Country.GB: "6505003000",
            Country.CH: "65050000",
            Country.NO: "65050000",
            Country.CA: "6505004000",
            Country.AU: "6505009044",
        },
        notes="GB: 6505003000 is a peaked cap; other wool hats are 6505009090",
    ),
    ProductCategory.COTTON_SOCKS: CategoryCodes(
        description="Cotton socks",
        codes={
            Country.US: "6115959000",
            Country.GB: "6115950000",
            Country.CH: "61159500",
            Country.NO: "61159590",
            Country.CA: "6115950010",
            Country.AU: "6115951052",
        },
        notes="NO: 61159590 'other' for all socks, 10.7%. Socks made elastic with elastomer yarn "
              "or rubber thread would be 61159510 at 5.9%, but the elastic type is not known, so "
              "'other' never underpays",
    ),
    ProductCategory.WOOL_SOCKS: CategoryCodes(
        description="Wool socks",
        codes={
            Country.US: "6115940000",
            Country.GB: "6115940000",
            Country.CH: "61159400",
            Country.NO: "61159490",
            Country.CA: "6115940000",
            Country.AU: "6115941061",
        },
        notes="NO: 61159490 'other' for all socks, 10.7%. Socks made elastic with elastomer yarn "
              "or rubber thread would be 61159410 at 5.9%, but the elastic type is not known, so "
              "'other' never underpays",
    ),
    ProductCategory.SYNTHETIC_BLEND_SOCKS: CategoryCodes(
        description="Synthetic-blend socks",
        codes={
            Country.US: "6115969020",
            Country.GB: "6115969900",
            Country.CH: "61159600",
            Country.NO: "61159690",
            Country.CA: "6115960010",
            Country.AU: "6115961054",
        },
        notes="NO: 61159690 'other' for all socks, 10.7%. Socks made elastic with elastomer yarn "
              "or rubber thread would be 61159610 at 5.9%, but the elastic type is not known, so "
              "'other' never underpays",
    ),
    ProductCategory.ENGINEER_BOOTS_WELT: CategoryCodes(
        description="Leather engineer boots, welted (pull-on)",
        codes={
            Country.US: "6403913040",
            Country.GB: "6403919600",
            Country.CH: "64039100",
            Country.NO: "64039100",
            Country.CA: "6403910010",
            Country.AU: "6403910007",
        },
        notes="GB: 6403919600 covers part of the calf (engineer boots). CA: 6403910010, all boots "
              "treated as work footwear",
    ),
    ProductCategory.WORK_BOOTS_WELT: CategoryCodes(
        description="Leather work boots, welted, lace-up",
        codes={
            Country.US: "6403913010",
            Country.GB: "6403911690",
            Country.CH: "64039100",
            Country.NO: "64039100",
            Country.CA: "6403910010",
            Country.AU: "6403910007",
        },
        notes="GB: 6403911690 covers the ankle but no part of the calf",
    ),
    ProductCategory.ENGINEER_OR_CASUAL_BOOTS_NON_WELT: CategoryCodes(
        description="Leather engineer or casual boots, not welted",
        codes={
            Country.US: "6403916075",
            Country.GB: "6403919600",
            Country.CH: "64039100",
            Country.NO: "64039100",
            Country.CA: "6403910010",
            Country.AU: "6403910007",
        },
        notes="GB: covers part of the calf (engineer boots); ankle-only boots would be 6403911690, "
              "same duty: 8%, 0% from Japan. CA: 6403910010, all boots treated as work footwear",
    ),
    ProductCategory.ATHLETIC_SNEAKERS_TEXTILE: CategoryCodes(
        description="Sneakers, athletic type, textile upper",
        codes={
            Country.US: "6404119020",
            Country.GB: "6404110000",
            Country.CH: "64041100",
            Country.NO: "64041100",
            Country.CA: "6404119990",
            Country.AU: "6404119002",
        },
    ),
    ProductCategory.NON_ATHLETIC_SNEAKERS: CategoryCodes(
        description="Sneakers, non-athletic, textile upper",
        codes={
            Country.US: "6404199030",
            Country.GB: "6404199000",
            Country.CH: "64041900",
            Country.NO: "64041900",
            Country.CA: "6404199091",
            Country.AU: "6404199059",
        },
    ),
    ProductCategory.LEATHER_SHOELACES: CategoryCodes(
        description="Leather laces",
        codes={
            Country.US: "4205002000",
            Country.GB: "4205009000",
            Country.CH: "42050000",
            Country.NO: "42050000",
            Country.CA: "4205000000",
            Country.AU: "4205009006",
        },
    ),
    ProductCategory.COTTON_SHOELACES: CategoryCodes(
        description="Textile shoelaces, cotton",
        codes={
            Country.US: "6307905010",
            Country.GB: "6307909899",
            Country.CH: "63079000",
            Country.NO: "63079080",
            Country.CA: "6307909300",
            Country.AU: "6307909908",
        },
    ),
    ProductCategory.OTHER_SHOELACES: CategoryCodes(
        description="Textile shoelaces, other fibres",
        codes={
            Country.US: "6307905020",
            Country.GB: "6307909899",
            Country.CH: "63079000",
            Country.NO: "63079080",
            Country.CA: "6307909990",
            Country.AU: "6307909908",
        },
    ),
    ProductCategory.LEATHER_JACKET: CategoryCodes(
        description="Leather jacket",
        codes={
            Country.US: "4203104030",
            Country.GB: "4203100000",
            Country.CH: "42031000",
            Country.NO: "42031001",
            Country.CA: "4203100051",
            Country.AU: "4203100001",
        },
    ),
    ProductCategory.LEATHER_SHIRT: CategoryCodes(
        description="Leather shirt / vest",
        codes={
            Country.US: "4203104085",
            Country.GB: "4203100000",
            Country.CH: "42031000",
            Country.NO: "42031004",
            Country.CA: "4203100090",
            Country.AU: "4203100002",
        },
    ),
    ProductCategory.LEATHER_BELT: CategoryCodes(
        description="Leather belt",
        codes={
            Country.US: "4203300000",
            Country.GB: "4203300090",
            Country.CH: "42033000",
            Country.NO: "42033000",
            Country.CA: "4203300000",
            Country.AU: "4203300035",
        },
    ),
    ProductCategory.LEATHER_CLOTHING_ACCESSORIES: CategoryCodes(
        description="Leather clothing accessories",
        codes={
            Country.US: "4203406000",
            Country.GB: "4203400090",
            Country.CH: "42034000",
            Country.NO: "42034000",
            Country.CA: "4203400000",
            Country.AU: "4203409037",
        },
        notes="AU: wrist straps are 4203401036",
    ),
    ProductCategory.LEATHER_ARTICLES: CategoryCodes(
        description="Other leather articles (keyrings etc.)",
        codes={
            Country.US: "4205008000",
            Country.GB: "4205009000",
            Country.CH: "42050000",
            Country.NO: "42050000",
            Country.CA: "4205000000",
            Country.AU: "4205009006",
        },
    ),
    ProductCategory.SYNTHETIC_DOCUMENT_CASE: CategoryCodes(
        description="Document case / briefcase, nylon or polyester",
        codes={
            Country.US: "4202128130",
            Country.GB: "4202129190",
            Country.CH: "42021200",
            Country.NO: "42021202",
            Country.CA: "4202121000",
            Country.AU: "4202121046",
        },
    ),
    ProductCategory.COTTON_HANDBAG: CategoryCodes(
        description="Handbag, cotton (canvas / denim)",
        codes={
            Country.US: "4202224500",
            Country.GB: "4202229090",
            Country.CH: "42022200",
            Country.NO: "42022200",
            Country.CA: "4202221000",
            Country.AU: "4202220014",
        },
    ),
    ProductCategory.SYNTHETIC_HANDBAG: CategoryCodes(
        description="Handbag, nylon or polyester",
        codes={
            Country.US: "4202228100",
            Country.GB: "4202229090",
            Country.CH: "42022200",
            Country.NO: "42022200",
            Country.CA: "4202221000",
            Country.AU: "4202220014",
        },
    ),
    ProductCategory.SYNTHETIC_BACKPACK: CategoryCodes(
        description="Backpack, nylon or polyester",
        codes={
            Country.US: "4202923120",
            Country.GB: "4202929190",
            Country.CH: "42029200",
            Country.NO: "42029201",
            Country.CA: "4202922090",
            Country.AU: "4202929041",
        },
        notes="AU: 4202929041 is under 30 L (Porter daypacks); 30 L or more is 4202929040",
    ),
    ProductCategory.SYNTHETIC_MESSENGER_OR_BRIEFCASE: CategoryCodes(
        description="Messenger bag / briefcase, nylon or polyester",
        codes={
            Country.US: "4202128130",
            Country.GB: "4202129190",
            Country.CH: "42021200",
            Country.NO: "42021202",
            Country.CA: "4202121000",
            Country.AU: "4202121046",
        },
    ),
    ProductCategory.SYNTHETIC_TRAVEL_BAG: CategoryCodes(
        description="Travel / shoulder bag, nylon or polyester",
        codes={
            Country.US: "4202923131",
            Country.GB: "4202929190",
            Country.CH: "42029200",
            Country.NO: "42029209",
            Country.CA: "4202929000",
            Country.AU: "4202929042",
        },
    ),
    ProductCategory.COTTON_TOTE_BAG: CategoryCodes(
        description="Cotton bag (denim or canvas tote, waist bag)",
        codes={
            Country.US: "4202921500",
            Country.GB: "4202929890",
            Country.CH: "42029200",
            Country.NO: "42029209",
            Country.CA: "4202929000",
            Country.AU: "4202929042",
        },
        notes="GB: other bags, not travelling bags (2%, 0% from Japan, same as travelling bags)",
    ),
    ProductCategory.COTTON_TRAVEL_BAG: CategoryCodes(
        description="Cotton travel bag (denim duffle, holdall)",
        codes={
            Country.US: "4202921500",
            Country.GB: "4202929190",
            Country.CH: "42029200",
            Country.NO: "42029209",
            Country.CA: "4202929000",
            Country.AU: "4202929042",
        },
        notes="US: travel, sports and similar bags of cotton, same as totes. GB: travelling-bags "
              "(2%, 0% from Japan)",
    ),
    ProductCategory.LEATHER_WAIST_BAG: CategoryCodes(
        description="Leather waist bag / belt bag",
        codes={
            Country.US: "4202919030",
            Country.GB: "4202918090",
            Country.CH: "42029100",
            Country.NO: "42029109",
            Country.CA: "4202919000",
            Country.AU: "4202919022",
        },
    ),
    ProductCategory.LEATHER_SLING_BAG: CategoryCodes(
        description="Leather shoulder / sling bag",
        codes={
            Country.US: "4202919030",
            Country.GB: "4202918090",
            Country.CH: "42029100",
            Country.NO: "42029109",
            Country.CA: "4202919000",
            Country.AU: "4202919022",
        },
    ),
    ProductCategory.COTTON_POUCH: CategoryCodes(
        description="Personal effects pouch, cotton",
        codes={
            Country.US: "4202324000",
            Country.GB: "4202329090",
            Country.CH: "42023200",
            Country.NO: "42023200",
            Country.CA: "4202321090",
            Country.AU: "4202329019",
        },
    ),
    ProductCategory.LEATHER_WALLET: CategoryCodes(
        description="Leather wallet",
        codes={
            Country.US: "4202316000",
            Country.GB: "4202310090",
            Country.CH: "42023100",
            Country.NO: "42023100",
            Country.CA: "4202310010",
            Country.AU: "4202311016",
        },
    ),
    ProductCategory.SYNTHETIC_WALLET: CategoryCodes(
        description="Nylon wallet",
        codes={
            Country.US: "4202329300",
            Country.GB: "4202329090",
            Country.CH: "42023200",
            Country.NO: "42023200",
            Country.CA: "4202321010",
            Country.AU: "4202321018",
        },
    ),
    ProductCategory.BRASS_KEY_HOOK: CategoryCodes(
        description="Brass key hook",
        codes={
            Country.US: "7419805050",
            Country.GB: "7419809098",
            Country.CH: "74198000",
            Country.NO: "74198000",
            Country.CA: "7419809090",
            Country.AU: "7419809013",
        },
    ),
    ProductCategory.KEY_RING: CategoryCodes(
        description="Key ring (brass)",
        codes={
            Country.US: "7419805050",
            Country.GB: "7419809098",
            Country.CH: "74198000",
            Country.NO: "74198000",
            Country.CA: "7419809090",
            Country.AU: "7419809013",
        },
    ),
    ProductCategory.BRASS_CHAIN: CategoryCodes(
        description="Brass wallet chain",
        codes={
            Country.US: "7419801700",
            Country.GB: "7419809098",
            Country.CH: "74198000",
            Country.NO: "74198000",
            Country.CA: "7419809090",
            Country.AU: "7419809013",
        },
    ),
    ProductCategory.SILVER_JEWELRY: CategoryCodes(
        description="Silver jewellery",
        codes={
            Country.US: "7113115000",
            Country.GB: "7113110000",
            Country.CH: "71131100",
            Country.NO: "71131100",
            Country.CA: "7113119090",
            Country.AU: "7113110011",
        },
    ),
    ProductCategory.BRASS_JEWELRY: CategoryCodes(
        description="Brass jewellery",
        codes={
            Country.US: "7117199000",
            Country.GB: "7117190090",
            Country.CH: "71171900",
            Country.NO: "71171900",
            Country.CA: "7117199000",
            Country.AU: "7117190029",
        },
    ),
    ProductCategory.COTTON_BANDANA_HANDKERCHIEF: CategoryCodes(
        description="Cotton bandana (no side over 60 cm)",
        codes={
            Country.US: "6213201000",
            Country.GB: "6213200090",
            Country.CH: "62132000",
            Country.NO: "62132000",
            Country.CA: "6213200000",
            Country.AU: "6213200057",
        },
    ),
    ProductCategory.COTTON_BANDANA_SCARF: CategoryCodes(
        description="Cotton bandana / scarf (side over 60 cm)",
        codes={
            Country.US: "6214900010",
            Country.GB: "6214900019",
            Country.CH: "62149000",
            Country.NO: "62149000",
            Country.CA: "6214900000",
            Country.AU: "6214900028",
        },
    ),
    ProductCategory.WOVEN_PATCH_COTTON: CategoryCodes(
        description="Patch, woven cotton",
        codes={
            Country.US: "5807102010",
            Country.GB: "5807101000",
            Country.CH: "58071000",
            Country.NO: "58071001",
            Country.CA: "5807100000",
            Country.AU: "5807100044",
        },
        notes="GB/NO: with a woven inscription or motif; plain woven patches are GB 5807109000, NO "
              "58071009",
    ),
    ProductCategory.WOVEN_PATCH_SYNTHETIC: CategoryCodes(
        description="Patch, woven polyester",
        codes={
            Country.US: "5807102020",
            Country.GB: "5807101000",
            Country.CH: "58071000",
            Country.NO: "58071001",
            Country.CA: "5807100000",
            Country.AU: "5807100044",
        },
        notes="GB/NO: with a woven inscription or motif; plain woven patches are GB 5807109000, NO "
              "58071009",
    ),
    ProductCategory.EMBROIDERED_PATCH_COTTON_OVER_200G: CategoryCodes(
        description="Patch, embroidered cotton (over 200 g/m2)",
        codes={
            Country.US: "5810910010",
            Country.GB: "5810911090",
            Country.CH: "58109100",
            Country.NO: "58109100",
            Country.CA: "5810910000",
            Country.AU: "5810910030",
        },
        notes="GB: 5810911090 if valued over GBP 14/kg net (check the invoice value per kg), "
              "otherwise 5810919090",
    ),
    ProductCategory.EMBROIDERED_PATCH_COTTON_UNDER_200G: CategoryCodes(
        description="Patch, embroidered cotton (200 g/m2 or less)",
        codes={
            Country.US: "5810910020",
            Country.GB: "5810911090",
            Country.CH: "58109100",
            Country.NO: "58109100",
            Country.CA: "5810910000",
            Country.AU: "5810910030",
        },
        notes="GB: 5810911090 if valued over GBP 14/kg net (check the invoice value per kg), "
              "otherwise 5810919090",
    ),
    ProductCategory.EMBROIDERED_PATCH_SYNTHETIC: CategoryCodes(
        description="Patch, embroidered polyester",
        codes={
            Country.US: "5810921000",
            Country.GB: "5810921090",
            Country.CH: "58109200",
            Country.NO: "58109200",
            Country.CA: "5810920000",
            Country.AU: "5810920031",
        },
        notes="GB: 5810921090 if valued over GBP 14/kg net (check the invoice value per kg), "
              "otherwise 5810929090",
    ),
    ProductCategory.PORCELAIN_MUG: CategoryCodes(
        description="China mug",
        codes={
            Country.US: "6911104500",
            Country.GB: "6911100090",
            Country.CH: "69111000",
            Country.NO: "69111000",
            Country.CA: "6911109090",
            Country.AU: "6911100036",
        },
    ),
    ProductCategory.LEATHER_POLISH_OR_CREAM: CategoryCodes(
        description="Shoe / leather polish or cream",
        codes={
            Country.US: "3405100000",
            Country.GB: "3405100000",
            Country.CH: "34051000",
            Country.NO: "34051000",
            Country.CA: "3405109000",
            Country.AU: "3405100029",
        },
    ),
    ProductCategory.LEATHER_OIL: CategoryCodes(
        description="Leather oil / conditioning preparation (no petroleum oil)",
        codes={
            Country.US: "3403915000",
            Country.GB: "3403910000",
            Country.CH: "34039100",
            Country.NO: "34039100",
            Country.CA: "3403919000",
            Country.AU: "3403919035",
        },
        notes="AU: other (liquid): Wesco Bee Oil and Leather Amore are both liquids. Solid or "
              "semi-solid would be 3403911034; both are $0.142 per kg or litre",
    ),
    ProductCategory.WOOL_BLANKET: CategoryCodes(
        description="Wool blanket (woven)",
        codes={
            Country.US: "6301200010",
            Country.GB: "6301209090",
            Country.CH: "63012000",
            Country.NO: "63012000",
            Country.CA: "6301200000",
            Country.AU: "6301200002",
        },
    ),
    ProductCategory.COTTON_TOWEL_SMALL: CategoryCodes(
        description="Cotton towel (terry), small: 25 x 125 cm",
        codes={
            Country.US: "6302600020",
            Country.GB: "6302600090",
            Country.CH: "63026000",
            Country.NO: "63026000",
            Country.CA: "6302600090",
            Country.AU: "6302600028",
        },
        notes="CA: other, not a bath towel. AU: other towels not exceeding 38 cm in width. Same "
              "duty for all CA (17%, Free from Japan) and AU (5%) choices",
    ),
    ProductCategory.COTTON_TOWEL_LARGE: CategoryCodes(
        description="Cotton towel (terry), large: 80 x 172 cm",
        codes={
            Country.US: "6302600020",
            Country.GB: "6302600090",
            Country.CH: "63026000",
            Country.NO: "63026000",
            Country.CA: "6302600010",
            Country.AU: "6302600031",
        },
        notes="CA: towels and sheets, bath. AU: other towels exceeding 75 cm in width. Same duty "
              "for all CA (17%, Free from Japan) and AU (5%) choices",
    ),
    ProductCategory.COTTON_APRON: CategoryCodes(
        description="Apron, cotton (unisex, classified as women's)",
        codes={
            Country.US: "6211421092",
            Country.GB: "6211421000",
            Country.CH: "62114200",
            Country.NO: "62114200",
            Country.CA: "6211420000",
            Country.AU: "6211420023",
        },
    ),
    ProductCategory.SYNTHETIC_MUFFLER: CategoryCodes(
        description="Scarf / muffler, synthetic",
        codes={
            Country.US: "6214300000",
            Country.GB: "6214300090",
            Country.CH: "62143000",
            Country.NO: "62143000",
            Country.CA: "6214309000",
            Country.AU: "6214300026",
        },
    ),
    ProductCategory.OTHER_TEXTILES: CategoryCodes(
        description="Denim keychain / other textile articles",
        codes={
            Country.US: "6307909891",
            Country.GB: "6307909899",
            Country.CH: "63079000",
            Country.NO: "63079080",
            Country.CA: "6307909300",
            Country.AU: "6307909908",
        },
        notes="CA: 6307909300 is for cotton; other fibres 6307909990",
    ),
    ProductCategory.CONSUMER_MAGAZINE: CategoryCodes(
        description="Magazine / periodical (printed)",
        codes={
            Country.US: "4902902060",
            Country.GB: "4902900000",
            Country.CH: "49029000",
            Country.NO: "49029009",
            Country.CA: "4902900090",
            Country.AU: "4902900019",
        },
    ),
    ProductCategory.PURE_HORSE_OIL: CategoryCodes(
        description="Horse oil, pure (leather care)",
        codes={
            Country.US: "1506000000",
            Country.GB: "1506000000",
            Country.CH: "15060099",
            Country.NO: "15060099",
            Country.CA: "1506000000",
            Country.AU: "1506000011",
        },
    ),
    ProductCategory.BRASS_LIGHTER: CategoryCodes(
        description="Pocket lighter (brass)",
        codes={
            Country.US: "9613808000",
            Country.GB: "9613800000",
            Country.CH: "96138000",
            Country.NO: "96138000",
            Country.CA: "9613809000",
            Country.AU: "9613809082",
        },
    ),
    ProductCategory.STEEL_CHAIN: CategoryCodes(
        description="Steel wallet chain",
        codes={
            Country.US: "7326908688",
            Country.GB: "7326909890",
            Country.CH: "73269000",
            Country.NO: "73269000",
            Country.CA: "7326909090",
            Country.AU: "7326909060",
        },
    ),
}


def get_country_codes(category: ProductCategory) -> dict[Country, str]:
    """Get the HS codes to upload for a product category, without the countries that have none"""
    return {country: code for country, code in COUNTRY_CODES[category].codes.items()
            if code is not None}


def get_us_hts_code(category: ProductCategory) -> str:
    """Get the US HTS code for a product category"""
    us_hts_code = COUNTRY_CODES[category].codes[Country.US]
    if us_hts_code is None:
        raise ValueError(f"No US HTS code for {category.name}")
    return us_hts_code
