COUNTRY HS CODE REFERENCE REVIEW
Reviewed: 2026-11-28

Files
- codex_country_hs_codes.csv: 101 category-keyed rows covering US, GB, CH, NO, CA and AU. Codes are strings, without punctuation.
- codex_country_hs_code_alternatives.csv: 134 conditional alternatives for 52 country cells that cannot be assigned from the broad category alone. Match category AND country AND the condition; do not select the first alternative by default.
- codex_country_hs_codes_review.csv: 606 country/category records recording the source proposal, retained/withheld code, reason, source, tariff edition and review date.

Scope
The input was references/claude_country_hs_codes.csv. It has not been changed. All 101 input categories are preserved, including categories sharing US codes. No application code or Shopify values were changed.

Entry validity versus product classification
All original GB entries were checked for a declarable entry in the official UK tariff API using as_of=2026-11-28. All original Canadian and Australian tariff/statistical combinations were found in the official downloaded chapter tables. Norwegian headings/suffixes were checked against the official 2026 tariff PDF; Swiss headings/suffixes against the official General Tariff effective 2025-03-01. Existence of an entry does not establish that every product within a broad category belongs there. This is a conditional reference, not an approved automatic-upload mapping or a binding customs ruling.

US: carried forward from the existing category reference; this review does not independently reclassify US products. Original US classification conditions are carried into assignment_conditions where available. These conditions are important (e.g. fibre, construction, stitch count, footwear type and value). Do not treat a matching HS6 prefix as proof that all national suffixes apply.
GB: official API entry lookup at 2026-11-28; the GB column is for Great Britain. Northern Ireland can require a different tariff treatment; do not assume this column resolves that workflow.
CH: General Tariff structure effective 2025-03-01, still linked by the Swiss authority when reviewed. Confirm the selected code in Tares for the import date before operational use; statistical keys and other declaration requirements are not included.
NO: official Tolltariffen 2026, Norwegian text. Elastic and non-elastic socks and synthetic filament construction have separate branches.
CA: T2026-2, effective 2026-09-01. CBSA has announced T2026-3 effective 2026-12-01. Revalidate before a December rollout; the future edition was deliberately not substituted for the currently effective edition in this review.
AU: official current ABF working tariff. The ten-digit values combine the eight-digit tariff item and its two-digit statistical code, as Claude's table does. Whether the Shopify/carrier workflow requires the statistical suffix is a separate integration question.

Important changes to interpretation
- LEATHER_OIL/AU: no unconditional paste default. 3403919035 is the liquid branch; 3403911034 is solid/semi-solid. Bee Oil still needs formulation confirmation, including no petroleum oils.
- SYNTHETIC_SHIRT/CA: polyester with tailored collar, other polyester and nylon/other man-made fibres differ.
- SYNTHETIC_UNDERWEAR/CA: modal and polyester differ; the original modal default is not generic for all man-made fibres.
- Cotton knitwear/CA: brushing/fleece and spandex content differ; spandex was missing from the source notes.
- Synthetic jackets/CA: nylon/polyester and anorak/other jacket/overcoat branches differ. A generic nylon default is insufficient.
- Cotton shirts/CA and AU: collar/composition and garment use are required. A workwear brand is not proof of the tariff's industrial category.
- UK cotton and synthetic jackets: garment weight is required; some options in the alternatives table only cover short jackets and are not a substitute for overcoat classification.
- UK wool knitwear: the heavy jersey/pullover rule depends on garment type, wool content and individual weight, not US stitch-count categories.
- Black/grey/white jeans/GB and CA: tariff denim construction must be established. The original generic category combines fabrics that can fall in different national subdivisions.
- Cotton overalls: UK industrial/occupational versus other; Canadian source code describes denim only. A non-denim Canadian classification is unresolved here.
- Backpacks/AU: less than 30 L versus at least 30 L.
- Towels/CA and AU: bath/hand/dish/washcloth and width/construction distinctions. AU special printed kitchen towel provisions must also be excluded before using the ordinary width alternatives.
- Norwegian socks: elastic-yarn/rubber-thread and synthetic filament distinctions.
- Boots: shaft coverage, size, sole/upper construction, work/casual status and the original US value/footwear conditions must be verified. Some alternative GB codes assume men's insoles at least 24 cm and exclude earlier special branches.
- UK embroidered patch value is a condition to verify; the source's unsupported assertion that all patches exceed GBP14/kg was removed.

Using these files
A blank country cell means NEEDS_PRODUCT_DETAILS, not zero duty, not HS6 fallback, and not a request to delete an existing Shopify code. Do not convert blanks to null mutations. The reference needs finer categories or explicit product attributes for those entries before automation.
A populated cell is a conditional candidate for the stated product category, not an unconditional approval for every item marketed with that name. Apply the original classification conditions and the per-country review notes. The alternatives file intentionally includes material/construction cases that may require a separate US category too; it is not a complete six-country row for each alternative.
No duty rates are included: tariff treatment, origin preferences, import VAT and other charges are separate from classification.

Official sources
UK: https://www.trade-tariff.service.gov.uk/
Canada: https://www.cbsa-asfc.gc.ca/trade-commerce/tariff-tarif/2026/menu-eng.html
Australia: https://www.abf.gov.au/importing-exporting-and-manufacturing/tariff-classification/current-tariff
Norway: https://www.toll.no/files/e9d43fc8a9d49f811d58e1aa47a752ff12b5560c.pdf
Switzerland: https://www.bazg.admin.ch/en/tares-application
US: https://hts.usitc.gov/
