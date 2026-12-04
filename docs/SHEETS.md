# Sheet layouts

Four sheets, all built from the same Qlik Cloud sheet template, **"Charts with filters on side"**. The template gives every sheet the same skeleton, so the app feels consistent:

```
+--------+---------------+---------------+---------------+
|        | KPI           | KPI           | KPI           |
| Filter +---------------+---------------+---------------+
| pane   | Bar chart     | Bar chart     | Bar chart     |
|        |               |               |               |
|        +---------------+---------------+---------------+
|        | Straight table                                |
+--------+-----------------------------------------------+
```

Each KPI and the bar chart under it sit together in one panel (Qlik calls it a layout container). The pairing is deliberate: the KPI gives the headline number and the chart under it explains it.

**Filter pane, the same on every sheet:** Year, Drug Type, Brand Name, Generic Name, Manufacturer.

Measure names refer to `docs/MEASURES.md`. Screenshots of each sheet are in `screenshots/`.

---

## Sheet 1: Overview

**Question it answers:** How much did Part D spend on drugs, at what cost per claim, how concentrated is it, and how is it moving year on year?

| Panel | KPI | Chart title | Chart dimension | Chart measure |
|---|---|---|---|---|
| 1 | Spending CY ($B) | Gross spending by year | Year | Spending |
| 2 | Cost per Claim CY | Cost per claim by year | Year | Cost per Claim |
| 3 | Top N Share of Spending | Top 10 drugs, current year (ignores selections) | Brand Name, limited to Top 10, Show others off | Spending CY (All Drugs) |

**Table:** "Year summary (beneficiary count is summed per drug, not unique people)". Columns: Year, Beneficiary-Drug Count, Claims, Cost per Claim, Drugs, Spending.

Checked in the app, no selections:

- KPIs: $288.7B, $168.65, 28.5%.
- Top 10 chart starts with Eliquis, then Ozempic, Jardiance, Mounjaro, Xarelto.

| Year | Beneficiary-Drug Count | Claims | Cost per Claim | Drugs | Spending |
|---|---|---|---|---|---|
| Totals | 2,260,706,353 | 7,805,247,108 | $155.26 | 3,625 | $1,211,861,364,201 |
| 2020 | 407,522,931 | 1,454,422,165 | $133.45 | 2,887 | $194,092,038,339 |
| 2021 | 422,904,431 | 1,483,268,229 | $143.95 | 3,054 | $213,513,349,361 |
| 2022 | 446,430,100 | 1,539,211,134 | $155.78 | 3,221 | $239,779,215,689 |
| 2023 | 478,572,738 | 1,616,688,565 | $170.60 | 3,405 | $275,808,918,753 |
| 2024 | 505,276,153 | 1,711,657,015 | $168.65 | 3,625 | $288,667,842,058 |

Spending year on year (+4.7%) is on the Brand vs Generic and Movers tables. Cost per claim year on year (-1.1%) is on the Movers table.

Selection test: select Brand Name = Eliquis. The first two panels drop to Eliquis ($20.8B, $863.42). Panel 3 does not move: 28.5% and all ten drugs still showing. That is the set analysis working as intended.

---

## Sheet 2: Drug Detail

**Question it answers:** For one drug, ingredient or manufacturer, what did it cost, how has it trended, what share of the market is it, and who makes it?

| Panel | KPI | Chart title | Chart dimension | Chart measure |
|---|---|---|---|---|
| 1 | Spending CY ($B) | Gross spending by year | Year | Spending |
| 2 | Cost per Claim CY | Cost per claim by year | Year | Cost per Claim |
| 3 | Share of Total Spending | Top 10 manufacturers by spending | Manufacturer, limited to Top 10, Show others off | Manufacturer Spending |

**Table:** "Drugs: prior year, current year and change". Columns: Brand Name, Drug Type, Generic Name, Claims CY, Cost per Claim CY, Spending CY, Spending PY, Spending YoY %. Sorted by Spending CY, largest first (Properties, Sorting, drag Spending CY to the top).

Checked in the app, no selections: KPIs $288.7B, $168.65, 100.0%. First table rows:

| Brand Name | Generic Name | Claims CY | Cost per Claim CY | Spending CY | Spending PY | YoY % |
|---|---|---|---|---|---|---|
| Eliquis | Apixaban | 24,061,332 | $863.42 | $20,774,929,225 | $18,273,451,967 | 13.7% |
| Ozempic | Semaglutide | 10,417,182 | $1,245.09 | $12,970,296,347 | $9,194,048,435 | 41.1% |
| Jardiance | Empagliflozin | 11,368,280 | $1,005.96 | $11,435,997,421 | $8,839,935,063 | 29.4% |
| Mounjaro | Tirzepatide | 5,105,397 | $1,241.22 | $6,336,942,641 | $2,361,384,157 | 168.4% |
| Xarelto | Rivaroxaban | 6,660,246 | $935.74 | $6,232,231,840 | $6,309,246,823 | -1.2% |

With Eliquis selected: Share of Total Spending reads 7.2%.

Note on the manufacturer chart: it uses the manufacturer-level table and adds up all selected years (2020 to 2024 when no year is selected), while the tiles above it show the current year. Selecting a manufacturer in the filter pane shows the drugs that manufacturer makes. The Spending measures on the rest of the sheet then show those drugs' full totals, across all their manufacturers. Only the Manufacturer Spending measure is that manufacturer's own part.

---

## Sheet 3: Brand vs Generic

**Question it answers:** How far apart are brand and generic cost per claim, what share of claims is generic, and what share of spending is brand?

| Panel | KPI | Chart title | Chart dimension | Chart measure |
|---|---|---|---|---|
| 1 | Brand Cost per Claim CY | Brand cost per claim by year | Year | Brand Cost per Claim |
| 2 | Generic Cost per Claim CY | Generic cost per claim by year | Year | Generic Cost per Claim |
| 3 | Generic Share of Claims CY | Brand share of gross spending by year | Year | Brand Share of Spending |

**Table:** "Brand vs generic, current year (Drug Type is derived from the product name)". Columns: Drug Type, Claims CY, Cost per Claim CY, Drugs, Spending CY, Spending YoY %.

Checked in the app, no selections: KPIs $1,163.45, $24.49, 87.3%.

| Drug Type | Claims CY | Cost per Claim CY | Drugs | Spending CY | Spending YoY % |
|---|---|---|---|---|---|
| Totals | 1,711,657,015 | $168.65 | 3,625 | $288,667,842,058 | 4.7% |
| Brand | 216,640,463 | $1,163.45 | 2,441 | $252,049,756,371 | 8.3% |
| Generic | 1,495,016,552 | $24.49 | 1,184 | $36,618,085,688 | -15.0% |

Panel 3 pairs two sides of one story: generics are 87% of claims (the KPI) while brands are 87% of gross spending (the chart, rising from 81% in 2020). The two figures are different and happen to round alike: 87.34% of claims and 87.31% of spending. The 2024 generic figures are affected by the 2024 pricing change described in the README.

The two cost per claim charts are separate on purpose. Brand is about 47 times generic, so on one axis the generic bars would be invisible.

---

## Sheet 4: Movers

**Question it answers:** Which drugs drove the change in spending from the prior year to the current year, up and down, and how much came from new drugs?

| Panel | KPI | Chart title | Chart dimension | Chart measure |
|---|---|---|---|---|
| 1 | Spending Change CY vs PY ($B) | Top 10 increases in spending | Brand Name, limited to Top 10, Show others off | Spending Change CY vs PY |
| 2 | Established Drugs Spending YoY % | Top 10 decreases in spending | Brand Name, limited to **Bottom** 10, Show others off | Spending Change CY vs PY |
| 3 | New Drugs in CY | Top 10 new drugs by spending | Brand Name, limited to Top 10, Show others off | New Drugs Spending CY |

**Table:** "Movers: prior year to current year, by drug". Columns: Brand Name, Drug Type, Generic Name, Cost per Claim YoY %, Spending Change CY vs PY, Spending CY, Spending PY, Spending YoY %. Sorted by Spending Change CY vs PY, largest first.

Checked in the app, no selections: KPIs $12.9B, 4.3%, 220.

| Brand Name | Generic Name | Cost per Claim YoY % | Spending Change | Spending CY | Spending PY | YoY % |
|---|---|---|---|---|---|---|
| Totals | | -1.1% | $12,858,923,306 | $288,667,842,058 | $275,808,918,753 | 4.7% |
| Mounjaro | Tirzepatide | -4.3% | $3,975,558,484 | $6,336,942,641 | $2,361,384,157 | 168.4% |
| Ozempic | Semaglutide | -6.2% | $3,776,247,912 | $12,970,296,347 | $9,194,048,435 | 41.1% |
| Jardiance | Empagliflozin | -7.2% | $2,596,062,358 | $11,435,997,421 | $8,839,935,063 | 29.4% |
| Eliquis | Apixaban | 0.1% | $2,501,477,258 | $20,774,929,225 | $18,273,451,967 | 13.7% |
| Vyndamax | Tafamidis | 0.4% | $1,481,152,349 | $2,830,811,857 | $1,349,659,508 | 109.7% |

Largest decreases (panel 2): Lantus Solostar, Trulicity, Novolog Flexpen, Symbicort, Levemir Flexpen. Largest new entries (panel 3): Dapagliflozin, Winrevair, Mirabegron ER. "New" means no reportable spending in the prior year, which is not always a launch.

Reading the table: Spending Change is the dollar impact. Spending YoY % is the growth rate. Cost per Claim YoY % shows whether the price of a fill moved. Mounjaro, Ozempic and Jardiance all grew strongly while their cost per claim fell, so that growth is volume, not price.
