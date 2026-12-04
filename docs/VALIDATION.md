# Validation

The figures on the app's sheets were checked against an independent calculation.

`verify/verify_partd.py` reads the same CMS file with pandas and repeats the load script's logic step by step: the same row filters, the same unpivot from one block of columns per year to one row per year, the same Drug Type rule. It then recomputes each measure and writes the results to `verify/verify_results.json`.

The table compares that output with what the reloaded Qlik app showed on 2026-12-04, with no selections unless stated. Dollar totals are compared to the dollar, because the last cent of a sum of thousands of decimal values can differ between tools. Percent measures are formatted to one decimal place in the app.

| Check | pandas | Qlik |
|---|---|---|
| Reload log: raw rows | 14,536 | 14536 |
| Reload log: Drug rows | 3,625 | 3625 |
| Reload log: DrugYear rows | 16,192 | 16192 |
| Reload log: ManufacturerYear rows | 45,213 | 45213 |
| Reload log: synthetic keys | 0 | 0 |
| Data model | 3 tables | 3 tables, 2 links |
| Spending CY | $288,667,842,058 | $288,667,842,058 |
| Spending PY | $275,808,918,753 | $275,808,918,753 |
| Spending YoY % | 4.66% | 4.7% |
| Spending Change CY vs PY | $12,858,923,306 | $12,858,923,306 |
| Claims CY | 1,711,657,015 | 1,711,657,015 |
| Cost per Claim CY | $168.65 | $168.65 |
| Cost per Claim YoY % | -1.14% | -1.1% |
| Brand / Generic Cost per Claim CY | $1,163.45 / $24.49 | $1,163.45 / $24.49 |
| Generic Share of Claims CY | 87.34% | 87.3% |
| Top N Share of Spending | 28.51% | 28.5% |
| Top N Share of Spending with Eliquis selected | 28.51% (unchanged) | 28.5% |
| Share of Total Spending with Eliquis selected | 7.20% | 7.2% |
| Established Drugs Spending YoY % | 4.25% | 4.3% |
| New Drugs in CY | 220 | 220 |
| Brand / Generic drugs | 2,441 / 1,184 | 2,441 / 1,184 |
| Brand / Generic spending 2024 | $252,049,756,371 / $36,618,085,688 | $252,049,756,371 / $36,618,085,688 |
| Five-year spending and claims | $1,211,861,364,201 / 7,805,247,108 | $1,211,861,364,201 / 7,805,247,108 |
| Spending by year, 2020 to 2024 | $194.09B, $213.51B, $239.78B, $275.81B, $288.67B | same |
| Cost per claim by year | $133.45, $143.95, $155.78, $170.60, $168.65 | same |
| Top five drugs, 2024 | Eliquis, Ozempic, Jardiance, Mounjaro, Xarelto | same order |
| Largest increases | Mounjaro +$3,975,558,484, Ozempic +$3,776,247,912 | same |

## What the check does not cover

- It confirms the app matches the source file. It does not confirm the source file is right.
- The Drug Type label is a naming rule. Both tools apply the same rule, so they agree with each other, but neither proves the rule is correct for every drug.
- Chart rendering and sort order were checked by eye, not by script.
- It is a second implementation of the same rules by the same author. It catches loading and expression mistakes, not a rule that is wrong in both.
- The manufacturer chart and the unit-cost fields are not checked.
- Six of the 33 measures were not viewed in the app: five were computed in pandas only, and Cost per Beneficiary has no single check value.
