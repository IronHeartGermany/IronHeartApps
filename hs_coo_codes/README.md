# hs_coo_codes

Adds customs codes to every product of the IRON HEART GERMANY Shopify store and uploads them
through the Shopify Admin API:

- **COO**: the country of origin.
- **HS code**: the 6-digit Harmonized System code.
- **Country HS codes**: the full code for each country we ship to outside the EU: United States,
  United Kingdom, Switzerland, Norway, Canada and Australia. EU orders need no customs codes.

The program reads a Shopify inventory export, works out a product category for every SKU from its
SKU and title, and looks up the codes of that category. It writes the codes to a new CSV and can
upload them to Shopify.

## Setup

Install [pixi](https://pixi.sh), then in this directory:

```bash
pixi install
pixi run test
```

## Shopify credentials

The upload uses the Shopify app **HS COO Codes** (Dev Dashboard, installed in the IRON HEART
GERMANY store with the scopes `read_products`, `read_inventory` and `write_inventory`). You do not
need to fetch an access token yourself: the program requests a new one on every run from the
client ID and client secret.

Set these environment variables in the terminal you run the program from:

| Variable | Value |
|---|---|
| `SHOPIFY_STORE` | `iron-heart-germany.myshopify.com` |
| `SHOPIFY_CLIENT_ID` | `0975faf4030ad0345b0c18dc51da35b6` |
| `SHOPIFY_CLIENT_SECRET` | the app's client secret |

The client secret is in the Shopify **Dev Dashboard** (dev.shopify.com): open the **HS COO Codes**
app and go to **Settings**.

```bash
export SHOPIFY_STORE=iron-heart-germany.myshopify.com
export SHOPIFY_CLIENT_ID=0975faf4030ad0345b0c18dc51da35b6
read -rs SHOPIFY_CLIENT_SECRET && export SHOPIFY_CLIENT_SECRET   # paste the secret, then Enter
```

`read -rs` keeps the secret out of the screen and the shell history. If the secret is stored in the
macOS Keychain, read it from there instead:

```bash
export SHOPIFY_CLIENT_SECRET=$(security find-generic-password -s "<service name>" -w)
```

The variables only last for that terminal window. Never put the client secret in a file in this
repository, in `pixi.toml` or in a `.env` file.

## Running the program

1. **Export the inventory** from the Shopify admin (Products → Inventory → Export) and save the CSV
   in `data/`, e.g. `data/inventory_export_261220.csv`.

2. **Create the codes and do a dry run.** The dry run reads Shopify and logs what would change,
   without changing anything:

   ```bash
   pixi run create-codes --input-file=data/inventory_export_261220.csv \
       --output-file=output/hs_codes_upload_261220.csv \
       --upload --dry-run &> logs/hs_codes_upload_261220_dryrun.log
   ```

3. **Check the log** (see below). It must end with `Dry run successful`.

4. **Upload**: the same command without `--dry-run`:

   ```bash
   pixi run create-codes --input-file=data/inventory_export_261220.csv \
       --output-file=output/hs_codes_upload_261220.csv \
       --upload &> logs/hs_codes_upload_261220.log
   ```

   It must end with `Upload to Shopify successful` and `(0 failed)` on every progress line.

5. **Verify**: run the dry run again. It should report
   `Shopify already synced with CSV - nothing to upload`.

Without `--upload`, `create-codes` only writes the output CSV.

### Reading the log

| Message | Meaning |
|---|---|
| `Could not determine HS Code ... (SKU=..., title=...)` | A new product that no rule recognises. See [New products](#new-products). |
| `HS_CODE ... does not match existing code ...` | The new HS code differs from the one in Shopify. Expected when a product was reclassified on purpose; otherwise check it. |
| `COO code ... does not match existing code ...` | The country of origin differs from the one in Shopify. Check which one is right. |
| `Would update <id> (SKU ...): <current> -> <new>` | Dry run: the codes this inventory item would get. |
| `SKU ... in CSV but not Shopify - cannot upload` | The SKU is in the export but not in the store. Nothing is uploaded until this is fixed. |
| `keeps country HS codes ... that the table leaves blank` | Shopify has a code for a country where the table has none for this category. It is kept; check whether it is still right. |
| `... rows do not have an SKU` / `... variants do not have an SKU` | Products without a SKU are skipped. |

## How the upload behaves

- Only the six countries above are sent. Codes that Shopify holds for any other country are kept.
- Shopify adds or replaces the country codes it is sent and keeps the others, so an upload can never
  remove a country code.
- Shopify does not validate the codes. The tests in `tests/test_country_codes.py` (digits, length
  per country, same 6-digit HS code as the US code) are the only check on the table.
- After each write the program reads the item back and compares it with the expected codes, so a
  code that was not stored as sent counts as a failure.
- Only items whose codes differ from the table are written, so a second run is quick.

## New products

When the log shows `Could not determine HS Code` for a new product:

1. Add a rule for it in `src/hs_coo_codes/hs_codes_for_ih.py` (Iron Heart) or
   `src/hs_coo_codes/hs_codes_for_non_ih.py` (other brands), usually by adding a word from its
   title to an existing rule. The rule returns a `ProductCategory`.
2. If no existing category fits, add one to `ProductCategory` in `src/hs_coo_codes/hs_codes.py` and
   its codes for all six countries to `COUNTRY_CODES` in `src/hs_coo_codes/country_codes.py`, with a
   description and notes on the choices.
3. Add a test case with the real SKU and title in `tests/test_hs_codes_for_ih.py` or
   `tests/test_hs_codes_for_non_ih.py`.
4. Run `pixi run export-country-codes` if the table changed, then `pixi run test` and
   `pixi run lint`.
5. Run the dry run and check that the product now gets the expected codes.

## The country code table

`COUNTRY_CODES` in `src/hs_coo_codes/country_codes.py` is the source of all codes. Every category
lists every country; `None` means no code is uploaded for that country on purpose, and the notes say
why. To change a code, edit the table, then run:

```bash
pixi run export-country-codes   # rewrites references/country_hs_codes.csv
pixi run test
```

`references/country_hs_codes.csv` is an export of the table for review, e.g. to send to the shop. A
test fails if it is out of date.

## Other commands

| Command | Purpose |
|---|---|
| `pixi run validate-inventory --input-file=<csv> [--check-hs] [--check-coo] [--check-us-hts]` | Check a CSV's columns and required values |
| `pixi run compare-inventory --input-file-1=<csv> --input-file-2=<csv>` | Compare two inventory CSVs, ignoring the codes |
| `pixi run export-country-codes [--output-file=<csv>]` | Export the country code table |
| `pixi run test` | Run the tests |
| `pixi run lint` | Run ruff |
