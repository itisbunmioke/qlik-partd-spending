# Medicare Part D Drug Spending, 2020 to 2024: a Qlik Sense app

A Qlik Sense app on public CMS data that answers the questions a pharmacy benefit analyst asks of drug spend: what was spent, on which drugs, how brand compares with generic, and which drugs moved the total from one year to the next.

It shows three Qlik skills on real data: a layered load script, a QVD layer, and set analysis. Every measure is reconciled against an independent calculation in pandas.

![Overview sheet](screenshots/1_overview.jpg)

## What the data says

- Gross Part D drug spending was **$288.7 billion in 2024**, up 4.7% on 2023, across 1.71 billion claims.
- Average cost per claim **fell 1.1%** to $168.65, so the growth came from volume, not from the average price of a fill.
- **Ten drugs account for 28.5%** of spending. Eliquis alone is 7.2%.
- Generic-named drugs are **87% of claims but 13% of gross spending**. A brand claim averaged $1,163.45 against $24.49 for a generic.
- The biggest increases were Mounjaro (+$3.98B), Ozempic (+$3.78B) and Jardiance (+$2.60B), each with a falling cost per claim. The biggest falls were several insulins (Lantus Solostar, Novolog Flexpen, Levemir Flexpen), Trulicity and Symbicort.
- 220 drugs appear in 2024 that had no spending in 2023. Drugs present in both years grew 4.3%.

Spending here is gross drug cost, before manufacturer rebates. Net cost is lower, especially for brands.

## Data source

| | |
|---|---|
| Dataset | Medicare Part D Spending by Drug |
| Publisher | Centers for Medicare & Medicaid Services (CMS), Office of Enterprise Data and Analytics |
| Page | https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-medicaid-spending-by-drug/medicare-part-d-spending-by-drug |
| File | `DSD_PTD_RY26_P04_V10_DY24_BGM.csv` (2026 release) |
| Years covered | 2020, 2021, 2022, 2023, 2024 |
| Size | 5,326,806 bytes, 14,536 rows, 46 columns |
| SHA-256 | `5dcc9d7bd7d7f88d9f6b24485c06d961ed6d70f9aa6deffa50dd47a6854c2a55` |
| Licence | US government work, public (https://www.usa.gov/government-works) |

The file has one row per drug (brand name plus generic name) per manufacturer, plus an "Overall" row per drug that totals its manufacturers. Each year has its own block of eight columns, so the file is wide.

Things to know before quoting any number:

- **Spending is gross.** It includes what plans and beneficiaries paid (ingredient cost, dispensing fee, sales tax, vaccine administration) and does not reflect manufacturer rebates or other price concessions.
- **Small numbers are removed.** A drug with fewer than 11 claims in 2024 is left out of the file. Earlier years with fewer than 11 claims are blank. A blank cannot be told apart from "not on the market that year".
- **Beneficiaries are counted per drug.** Adding them across drugs counts a person once for each drug they take.
- **There is no brand/generic flag.** This app derives one (see below).
- **A `*` at the end of a brand name** is the CMS marker that the drug's unit price mixes more than one route of administration. Names are loaded exactly as published.

## Data model

```
Drug                         DrugYear (fact)                ManufacturerYear
----------------------       --------------------------     ----------------------
DrugKey  ----------------->  DrugKey
Brand Name                   %DrugYearKey  -------------->  %DrugYearKey
Generic Name                 Year                           Manufacturer
Drug Type                    Total Spending                 Mfr Spending
Manufacturer Count           Total Dosage Units             Mfr Claims
Unit Cost Change vs          Total Claims
  Prior Year                 Total Beneficiaries
Unit Cost CAGR               Avg Spend per Dosage Unit
                             Outlier Flag

3,625 rows                   16,192 rows                    45,213 rows
1 per drug                   1 per drug per year            1 per drug, manufacturer, year
```

![Data model](screenshots/5_data_model.jpg)

- **Drug** is the dimension. `DrugKey` is brand name and generic name joined with `|`, because a brand name alone is not unique (117 brand names appear with more than one generic name).
- **DrugYear** is the fact table at drug-by-year grain, built from the "Overall" rows. The wide file is unpivoted with a year loop: 3,625 drugs times 5 years is 18,125 possible rows, and 1,933 drug-years with no reportable data are left out, giving 16,192.
- **ManufacturerYear** holds the manufacturer-level rows (968 manufacturers). It links through a single combined key and has no `DrugKey` or `Year` of its own, which avoids a synthetic key. In 2024 its spending and claims add up exactly to the drug totals.
- Ratios (cost per claim, cost per beneficiary) are not stored. They are calculated in the measures as sum divided by sum so they are right at any level.

### Derived field: Drug Type

CMS does not say whether a row is a brand or a generic. The script labels a row **Generic** when the product name starts with the same first word as the generic (ingredient) name, for example "Metformin HCl ER" / "Metformin HCl", and **Brand** otherwise, for example "Eliquis" / "Apixaban".

Result: 2,441 Brand, 1,184 Generic. In 2024 that puts generics at 87.3% of claims, in line with the widely reported pattern of generics being close to nine in ten prescriptions.

Limits: it is a naming rule, not a regulatory status. Unbranded biologics and authorised generics sold under the ingredient name count as Generic. Branded supplies (pen needles, syringes) count as Brand. A generic sold under an abbreviated name that does not start with the ingredient's first word would be missed. In a production setting this flag would come from a drug reference file joined at NDC level.

## Load script

[`scripts/PartD_LoadScript.qvs`](scripts/PartD_LoadScript.qvs), five sections after Qlik's own Main section:

| Section | What it does |
|---|---|
| 1 Config | Number separators, file paths, first and last year, top-N size. The only section to edit for a new CMS release. |
| 2 Extract | Loads the CSV as published and stores it as `PartD_Extract_Raw.qvd`. No business rules. |
| 3 Transform | Reads the extract QVD. Builds Drug, unpivots the year blocks into DrugYear and ManufacturerYear with a `FOR` loop, turns blanks into NULL, stores three QVDs. |
| 4 Model | Loads the app's data model from the three transform QVDs only. |
| 5 Checks | Writes the row counts to the reload log. |

## Set analysis

All 33 measures are in [`docs/MEASURES.md`](docs/MEASURES.md), each with a one-line explanation. The main patterns:

| Purpose | Pattern |
|---|---|
| Current year, whatever is selected | `Sum({<Year={$(=Max(Year))}>} [Total Spending])` |
| Prior year | `Sum({<Year={$(=Max(Year)-1)}>} [Total Spending])` |
| Brand only, current year | `{<Year={$(=Max(Year))}, [Drug Type]={'Brand'}>}` |
| Share that ignores a selection in one field | `... / Sum({<[Drug Type]=>} [Total Claims])` |
| Whole-market benchmark that ignores all selections | `Sum({1<Year={$(=Max(Year))}>} [Total Spending])` |
| Top-N share with a ranking search inside the set | `DrugKey={"=Rank(Sum({1<...>} [Total Spending])) <= $(vTopN)"}` |
| Drugs present in the prior year / new this year | `DrugKey=P({<Year={...}>} DrugKey)` and `E(...)` |

The top-10 chart and the top-10 share deliberately ignore selections. With Eliquis selected, the rest of the sheet follows the selection while the benchmark stays put:

![Overview with Eliquis selected](screenshots/1b_overview_with_eliquis_selected.jpg)

## Sheets

| Sheet | Question it answers |
|---|---|
| Overview | How much did Part D spend on drugs, at what cost per claim, how concentrated is it, and how is it moving year on year? |
| Drug Detail | For one drug, ingredient or manufacturer, what did it cost, how has it trended, what share of the market is it, and who makes it? |
| Brand vs Generic | How far apart are brand and generic cost per claim, what share of claims is generic, and what share of spending is brand? |
| Movers | Which drugs drove the change in spending from the prior year, up and down, and how much came from new drugs? |

Layouts and checked values are in [`docs/SHEETS.md`](docs/SHEETS.md).

| | |
|---|---|
| ![Drug Detail](screenshots/2_drug_detail.jpg) | ![Brand vs Generic](screenshots/3_brand_vs_generic.jpg) |
| ![Movers](screenshots/4_movers.jpg) | ![Reload log](screenshots/6_reload_log.jpg) |

## Validation

[`verify/verify_partd.py`](verify/verify_partd.py) repeats the script's logic in pandas (same filters, same unpivot, same Drug Type rule) and recomputes every measure. The reloaded app was then checked against it: row counts, totals, ratios, the top-10 share and the movers all match. The full table is in [`docs/VALIDATION.md`](docs/VALIDATION.md).

```
python -I verify/verify_partd.py data/raw/DSD_PTD_RY26_P04_V10_DY24_BGM.csv verify/verify_results.json
```

## How to run it

1. Upload `data/raw/DSD_PTD_RY26_P04_V10_DY24_BGM.csv` to the DataFiles area of a Qlik Cloud space.
2. Create a new app. In the Data load editor, add the five sections of `scripts/PartD_LoadScript.qvs`, each as its own section after Main.
3. Select **Load data**. The log should show: raw 14,536, Drug 3,625, DrugYear 16,192, ManufacturerYear 45,213, and 0 synthetic keys.

For a new CMS release, change `vRawFile`, `vFirstYear` and `vLastYear` in section 1, reload, and re-run the pandas check.

## Limits

- One public file of 14,536 rows. This shows method, not performance at scale.
- Gross spending only. No rebates, no plan or member detail, no NDC-level data.
- Brand or generic is a derived label.
- Built in Qlik Cloud Analytics. It reads a flat file, not SQL Server or Oracle. In the script only the Extract section would change for a database source.

## Folder layout

```
README.md
scripts/        PartD_LoadScript.qvs
docs/           MEASURES.md, SHEETS.md, VALIDATION.md
data/raw/       the CMS file as downloaded
data/qvd/       QVDs land here when run on Qlik Sense Desktop (not committed)
verify/         pandas check and its results
screenshots/    one image per sheet, the data model, the reload log and the QVD catalog
```
