# Measures

These are the 33 master measures in the app, with the exact names used. All are master items. Number formatting is **Custom**, with the pattern shown.

**Check** is the value the measure shows with no selections. "Qlik" in the last column means the value was seen in the reloaded app on 2026-12-04 and matched the pandas check (`verify/verify_results.json`). "pandas" means it was computed in pandas and the measure exists in the app but was not displayed on its own.

Reading a set expression: the part inside `{ }` says *which rows to add up*, replacing or ignoring what the user has selected. `$` means the current selections (the default), `1` means all data, and `<Field={value}>` overrides the selection in one field.

`$(=Max(Year))` is a dollar-sign expansion: Qlik works out the latest year in the current selection first, then puts that number into the expression. With nothing selected it is 2024. If the user selects 2022, it becomes 2022 and the prior year becomes 2021.

Measure names are deliberately different from field names (the measure is "Spending", the field is `[Total Spending]`). Qlik advises against giving a measure the same name as a field.

Dollar totals are sums of thousands of decimal values, so compare them to the dollar. The last cent can differ between tools because of floating-point rounding.

## Base measures (no set analysis)

These follow whatever is selected, including Year. Use them in trends with Year as the dimension.

| Name | Expression | Pattern | Check | Seen in |
|---|---|---|---|---|
| Spending | `Sum([Total Spending])` | `$#,##0` | $1,211,861,364,201 (five years) | Qlik |
| Claims | `Sum([Total Claims])` | `#,##0` | 7,805,247,108 (five years) | Qlik |
| Cost per Claim | `Sum([Total Spending]) / Sum([Total Claims])` | `$#,##0.00` | by year: $133.45, $143.95, $155.78, $170.60, $168.65 | Qlik |
| Beneficiary-Drug Count | `Sum([Total Beneficiaries])` | `#,##0` | 2024: 505,276,153 | Qlik |
| Drugs | `Count(DISTINCT DrugKey)` | `#,##0` | 3,625 | Qlik |
| Cost per Beneficiary | `Sum([Total Spending]) / Sum([Total Beneficiaries])` | `$#,##0.00` | use for one drug and one year | not on a sheet |
| Manufacturer Spending | `Sum([Mfr Spending])` | `$#,##0` | same as Spending | Qlik (chart) |

Cost per Claim is a ratio of two sums, not an average of the CMS per-row averages, so it stays correct at any level (one drug, a drug type, the whole market).

Beneficiary-Drug Count is named that way on purpose. CMS counts beneficiaries per drug, so a person taking three drugs is counted three times in a total. It is exact for one drug where CMS publishes it (the count is blank for 199 drugs in 2024) and an over-count across drugs. Never label it "unique beneficiaries".

## Current year against prior year

| Name | Expression | Pattern | Check | Seen in |
|---|---|---|---|---|
| Spending CY | `Sum({<Year={$(=Max(Year))}>} [Total Spending])` | `$#,##0` | $288,667,842,058 | Qlik |
| Spending CY ($B) | `Sum({<Year={$(=Max(Year))}>} [Total Spending]) / 1000000000` | `$#,##0.0B` | $288.7B | Qlik |
| Spending PY | `Sum({<Year={$(=Max(Year)-1)}>} [Total Spending])` | `$#,##0` | $275,808,918,753 | Qlik |
| Spending YoY % | `Sum({<Year={$(=Max(Year))}>} [Total Spending]) / Sum({<Year={$(=Max(Year)-1)}>} [Total Spending]) - 1` | `0.0%` | 4.7% | Qlik |
| Spending Change CY vs PY | `Sum({<Year={$(=Max(Year))}>} [Total Spending]) - Sum({<Year={$(=Max(Year)-1)}>} [Total Spending])` | `$#,##0` | $12,858,923,306 | Qlik |
| Spending Change CY vs PY ($B) | `(Sum({<Year={$(=Max(Year))}>} [Total Spending]) - Sum({<Year={$(=Max(Year)-1)}>} [Total Spending])) / 1000000000` | `$#,##0.0B` | $12.9B | Qlik |
| Claims CY | `Sum({<Year={$(=Max(Year))}>} [Total Claims])` | `#,##0` | 1,711,657,015 | Qlik |
| Beneficiary-Drug Count CY | `Sum({<Year={$(=Max(Year))}>} [Total Beneficiaries])` | `#,##0` | 505,276,153 | pandas |
| Cost per Claim CY | `Sum({<Year={$(=Max(Year))}>} [Total Spending]) / Sum({<Year={$(=Max(Year))}>} [Total Claims])` | `$#,##0.00` | $168.65 | Qlik |
| Cost per Claim PY | `Sum({<Year={$(=Max(Year)-1)}>} [Total Spending]) / Sum({<Year={$(=Max(Year)-1)}>} [Total Claims])` | `$#,##0.00` | $170.60 | pandas |
| Cost per Claim YoY % | `(Sum({<Year={$(=Max(Year))}>} [Total Spending]) / Sum({<Year={$(=Max(Year))}>} [Total Claims])) / (Sum({<Year={$(=Max(Year)-1)}>} [Total Spending]) / Sum({<Year={$(=Max(Year)-1)}>} [Total Claims])) - 1` | `0.0%` | -1.1% | Qlik |

In one plain line each:

- **Spending CY** Add up spending for the latest year in the current selection, whatever years are selected.
- **Spending PY** Add up spending for the year before that one.
- **Spending YoY %** How much spending grew from the prior year to the current year.
- **Spending Change CY vs PY** The dollar change in spending from the prior year. The movers sheet ranks on this.
- **Claims CY, Beneficiary-Drug Count CY** Claims and the beneficiary count for the latest year only.
- **Cost per Claim CY, PY** Spending divided by claims, for the current year and for the prior year.
- **Cost per Claim YoY %** How much the average cost of a claim moved from the prior year.
- **The two ($B) measures** The same figure divided by one billion, so a KPI tile shows "$288.7B" and not a 15-digit number.

Do not use these in a chart that has Year as its dimension. The set fixes the year once for the whole chart. For trends by Year, use the base measures.

## Brand against generic

| Name | Expression | Pattern | Check | Seen in |
|---|---|---|---|---|
| Brand Cost per Claim CY | `Sum({<Year={$(=Max(Year))}, [Drug Type]={'Brand'}>} [Total Spending]) / Sum({<Year={$(=Max(Year))}, [Drug Type]={'Brand'}>} [Total Claims])` | `$#,##0.00` | $1,163.45 | Qlik |
| Generic Cost per Claim CY | `Sum({<Year={$(=Max(Year))}, [Drug Type]={'Generic'}>} [Total Spending]) / Sum({<Year={$(=Max(Year))}, [Drug Type]={'Generic'}>} [Total Claims])` | `$#,##0.00` | $24.49 | Qlik |
| Generic Share of Claims CY | `Sum({<Year={$(=Max(Year))}, [Drug Type]={'Generic'}>} [Total Claims]) / Sum({<Year={$(=Max(Year))}, [Drug Type]=>} [Total Claims])` | `0.0%` | 87.3% | Qlik |
| Brand Share of Spending CY | `Sum({<Year={$(=Max(Year))}, [Drug Type]={'Brand'}>} [Total Spending]) / Sum({<Year={$(=Max(Year))}, [Drug Type]=>} [Total Spending])` | `0.0%` | 87.3% | pandas |
| Brand Cost per Claim | `Sum({<[Drug Type]={'Brand'}>} [Total Spending]) / Sum({<[Drug Type]={'Brand'}>} [Total Claims])` | `$#,##0.00` | by year, see below | Qlik (chart) |
| Generic Cost per Claim | `Sum({<[Drug Type]={'Generic'}>} [Total Spending]) / Sum({<[Drug Type]={'Generic'}>} [Total Claims])` | `$#,##0.00` | by year, see below | Qlik (chart) |
| Generic Share of Claims | `Sum({<[Drug Type]={'Generic'}>} [Total Claims]) / Sum({<[Drug Type]=>} [Total Claims])` | `0.0%` | by year, see below | pandas |
| Brand Share of Spending | `Sum({<[Drug Type]={'Brand'}>} [Total Spending]) / Sum({<[Drug Type]=>} [Total Spending])` | `0.0%` | by year, see below | Qlik (chart) |

There are two versions of each. The "CY" versions pin the year and feed the KPI tiles. The versions without "CY" have no year in the set, so they follow the Year dimension and feed the trend charts.

- **Brand Cost per Claim CY** Average cost of a claim in the current year counting only brand-named drugs, even if the user has selected generics.
- **Generic Cost per Claim CY** The same for generic-named drugs.
- **Generic Share of Claims CY** Of the current-year claims in the selection, the share filled with a generic-named drug. `[Drug Type]=` with nothing after it means "ignore any selection in Drug Type", so the bottom of the fraction covers both drug types even when the user has selected one. Other selections (an ingredient, a manufacturer) still apply to both halves.
- **Brand Share of Spending CY** Of current-year spending in the selection, the share that went on brand-named drugs. Same technique.

Do not use the share measures in a chart that has Drug Type as its dimension: each row is already limited to one drug type, so they would show 100% and 0%.

Trend check by year:

| Year | Brand cost per claim | Generic cost per claim | Generic share of claims | Brand share of spending |
|------|------|------|------|------|
| 2020 | $880.90 | $28.85 | 87.72% | 81.04% |
| 2021 | $989.80 | $28.78 | 88.02% | 82.40% |
| 2022 | $1,082.66 | $29.88 | 88.04% | 83.11% |
| 2023 | $1,136.58 | $30.50 | 87.33% | 84.39% |
| 2024 | $1,163.45 | $24.49 | 87.34% | 87.31% |

## Top N that ignores selections

| Name | Expression | Pattern | Check | Seen in |
|---|---|---|---|---|
| Spending CY (All Drugs) | `Sum({1<Year={$(=Max(Year))}>} [Total Spending])` | `$#,##0` | Eliquis $20.77B is the top bar | Qlik (chart) |
| Share of Total Spending | `Sum({<Year={$(=Max(Year))}>} [Total Spending]) / Sum({1<Year={$(=Max(Year))}>} [Total Spending])` | `0.0%` | 100.0%. With Eliquis selected: 7.2% | Qlik, both |
| Top N Share of Spending | `Sum({1<Year={$(=Max(Year))}, DrugKey={"=Rank(Sum({1<Year={$(=Max(Year))}>} [Total Spending])) <= $(vTopN)"}>} [Total Spending]) / Sum({1<Year={$(=Max(Year))}>} [Total Spending])` | `0.0%` | 28.5%. With Eliquis selected: still 28.5% | Qlik, both |

- **Spending CY (All Drugs)** Spending for the current year across the whole market. The `1` throws away every selection, then the year is put back, so the figure follows the year being viewed but nothing else. It feeds the "Top 10 drugs" chart so the market leaders stay on screen as a benchmark when the user drills into one drug.
- **Share of Total Spending** The selected drugs' spending as a share of the whole market. The top of the fraction respects selections, the bottom ignores them.
- **Top N Share of Spending** The share of all spending that goes on the N biggest drugs. Inside the set, the search in double quotes ranks every drug by its current-year spending and keeps those ranked N or better. `vTopN` is set to 10 in the load script.

Why ignoring selections is the right behavior here: a top-10 list and a market total are reference points. If they shrank to the user's selection, a selected drug would always look like 100% of the market and rank 1 of 1.

This was tested in the app: with Eliquis selected, the KPIs on the sheet dropped to Eliquis ($20.8B, $863.42 per claim), the Top 10 chart kept all ten drugs and Top N Share of Spending stayed at 28.5%. See `screenshots/1b_overview_with_eliquis_selected.jpg`.

## Movers

| Name | Expression | Pattern | Check | Seen in |
|---|---|---|---|---|
| Established Drugs Spending YoY % | `Sum({<Year={$(=Max(Year))}, DrugKey=P({<Year={$(=Max(Year)-1)}>} DrugKey)>} [Total Spending]) / Sum({<Year={$(=Max(Year)-1)}, DrugKey=P({<Year={$(=Max(Year))}>} DrugKey)>} [Total Spending]) - 1` | `0.0%` | 4.3% | Qlik |
| New Drugs in CY | `Count({<Year={$(=Max(Year))}, DrugKey=E({<Year={$(=Max(Year)-1)}>} DrugKey)>} DISTINCT DrugKey)` | `#,##0` | 220 | Qlik |
| New Drugs Spending CY | `Sum({<Year={$(=Max(Year))}, DrugKey=E({<Year={$(=Max(Year)-1)}>} DrugKey)>} [Total Spending])` | `$#,##0` | Dapagliflozin is the top bar | Qlik (chart) |
| New Drugs Spending CY ($B) | `Sum({<Year={$(=Max(Year))}, DrugKey=E({<Year={$(=Max(Year)-1)}>} DrugKey)>} [Total Spending]) / 1000000000` | `$#,##0.00B` | $1.13B | pandas |

- **Established Drugs Spending YoY %** Growth in spending counting only drugs that have spending in both years. `P()` returns the drugs that are possible (have data) in a given year. The top of the fraction is current-year spending for drugs that existed in the prior year. The bottom is prior-year spending for drugs that still exist in the current year.
- **New Drugs in CY** How many drugs have current-year spending but none in the prior year. `E()` returns the drugs that are excluded (have no data) in the prior year.
- **New Drugs Spending CY** What those new drugs cost in the current year. "New" means no reportable spending in the prior year. That is not always a launch: 23 of the 220 had spending in an earlier year.

Together these split the 4.7% growth into "existing drugs grew 4.3%" and "220 new entries added $1.13 billion". A fuller trend analysis would go on to split the 4.3% into utilization, unit cost and mix, using the dosage-unit fields that are loaded but not yet used in a measure.
