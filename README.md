# Sales Performance & Profitability Dashboard

**Portfolio project 1** | Power BI, Power Query, Excel | Retail sales, Jan-Dec 2025 | INR

## Business problem

A retail business needs to compare sales and gross profitability across five regions and five product categories. The report answers: Which region delivers the most net revenue and profit? Which region has the weakest gross margin? How do results change month to month? Where might product mix or discounting warrant investigation?

This is a **synthetic educational dataset**, not customer or company data. All 10,720 raw rows were created reproducibly with seed 20261231. Do not present this as real corporate experience.

## Public web demo

The self-contained interactive dashboard in `site/index.html` is intended for a static website deployment. It uses the same simulated summary data as the workbook and Power BI deliverable; it is not a native published Power BI report.

## Open the project

1. Extract this ZIP to a short folder path, such as `C:\\SalesProject`.
2. For a quick offline interactive view, open **Dashboard_Preview.html** in a modern browser. Filter by region, product category or month; reset filters or export selected regional results to CSV. The HTML preview is separate from the native Power BI report.
3. Open **Sales_Analysis.xlsx** in Excel. The Dashboard sheet uses live formulas over the 10,400 records on Clean Sales. The source CSV files can also be opened in Excel.
4. On a Windows PC with recent **Power BI Desktop**, open **powerbi/Sales Performance.pbip**. Keep the .Report and .SemanticModel folders beside it. The report source contains four cards, three slicers and four charts.
5. Select **Home > Refresh** to populate the model if required. The model includes the simulated raw CSV in compressed form, so no network source or external CSV path is required for this approach.
6. If the project format is not enabled, enable the Power BI project/PBIR features available in your Desktop version, restart if prompted, then reopen. Inspect the report, verify the control totals below, and save as `.pbix` from File > Save as when you need a single native report file.
7. Optional: import **powerbi/Sales_Theme.json** using View > Themes > Browse for themes.

**Validation note:** The data pipeline, Python control totals, HTML calculation/filter logic and Excel calculations were independently checked. Power BI Desktop is not installed in the build environment, so the PBIP source was generated against the publicly documented project format but its opening, Power Query refresh, visual rendering and native interactions must be verified in Power BI Desktop. A PBIX file is not included. The instructions below provide a manual rebuild path if needed.

## What is in the package?

| File | Purpose |
|---|---|
| data/sales_raw.csv | Raw data containing intentionally duplicated, invalid and inconsistent records |
| data/sales_clean.csv | Independently cleaned reference data with calculated revenue, cost and profit |
| data/summary.json | Audited KPI and group totals |
| Sales_Analysis.xlsx | Formula-driven Excel dashboard and cleaned sales table |
| Dashboard_Preview.html | Offline filtered dashboard preview using the same source totals |
| powerbi/Sales Performance.pbip | Power BI project shortcut |
| powerbi/Sales Performance.Report | Report definition with cards, charts and slicers |
| powerbi/Sales Performance.SemanticModel | Semantic model: M query and DAX measures |
| powerbi/Sales_PowerQuery.m | Readable Power Query transformation for manual CSV import |
| powerbi/DAX_Measures.txt | Copyable DAX measures |
| powerbi/Sales_Theme.json | Optional report theme |
| analysis/build_data.py | Reproducible data generation, cleaning and independent controls |
| analysis/build_powerbi.py / build_preview.py | Rebuilds the Power BI project and offline preview |
| analysis/Interview_Guide.md | Project walkthrough, interview questions and practice activities |

## Data cleaning and validation (Power Query)

Raw records: **10,720**. Invalid records removed: **80**. Duplicates removed on OrderID: **240**. Clean records: **10,400** unique orders. All figures are after cleaning.

The source has one row per order. Every valid order has a date, region, category, product, positive integer quantity, positive unit price, nonnegative unit cost, and discount from 0 to 1 inclusive.

1. Read the CSV and promote the header row.
2. Trim OrderID, Region, Category and Product; normalize Region and Category to proper case.
3. Assign types (date, whole number, currency and decimal).
4. Remove conversion errors and filter missing/invalid fields.
5. Remove duplicate OrderID values. The generated duplicates are exact copies of valid orders.
6. Derive Month as YYYY-MM, then calculate Revenue, Cost and Profit.
7. Sort the resulting records by OrderID. Validate the count, unique keys, five regions and totals.

### Data dictionary

| Column | Meaning |
|---|---|
| OrderID | Unique order identifier, one order per row |
| OrderDate | Order date in 2025 |
| Region | North, South, East, West or Central |
| Category / Product | Product group and product name |
| Quantity | Units sold on the order |
| UnitPrice | List price per unit (INR) |
| UnitCost | Product cost per unit (INR) |
| Discount | Fraction of list price reduced: 0.10 = 10% |
| Month | Order month; YYYY-MM sorts chronologically |
| Revenue | Quantity × UnitPrice × (1 − Discount), rounded to 2 decimals |
| Cost | Quantity × UnitCost, rounded to 2 decimals |
| Profit | Revenue − Cost (gross profit, not net income) |

## Verified control totals

| KPI | Value |
|---|---:|
| Raw records | 10,720 |
| Valid unique orders | 10,400 |
| Units sold | 16,211 |
| Net sales | ₹31,39,475.71 |
| Product cost | ₹19,66,295.23 |
| Gross profit | ₹11,73,180.48 |
| Gross margin | 37.37% |
| Average order value | ₹301.87 |

Gross margin = total gross profit / total net sales. Do not average transaction margins. The total counts distinct OrderID. Currency is INR; 1 lakh = ₹1,00,000. Taxes, shipping, rent and operating expenses are not modeled.

| Region | Orders | Net sales (INR) | Gross profit (INR) | Gross margin |
|---|---:|---:|---:|---:|
| South | 2,490 | 7,62,761.32 | 3,15,193.00 | 41.32% |
| North | 2,509 | 7,48,850.62 | 2,69,913.07 | 36.04% |
| West | 2,377 | 7,19,619.70 | 2,75,973.16 | 38.35% |
| East | 1,639 | 4,93,543.24 | 1,75,546.42 | 35.57% |
| Central | 1,385 | 4,14,700.83 | 1,36,554.83 | 32.93% |

## Findings and recommendations (simulated dataset)

- **South** leads both revenue (₹7.63 lakh) and gross profit (₹3.15 lakh), with the highest region-level margin at 41.32%. Compare its product mix, promotional strategy and modeled costs with other regions.
- **Central** has the lowest gross margin, 32.93%. Explore discount levels, unit costs and category mix rather than assuming any single causal explanation.
- **November** has the highest monthly revenue, ₹3.78 lakh. Investigate the seasonal order pattern and use it to guide an inventory planning discussion.
- **Home & Kitchen** is the highest-revenue category (₹8.86 lakh); **Electronics Accessories** has the lowest category margin (32.72%). Examine pricing and discount policies by product while protecting volume.

These are descriptive insights from the simulated scenario, not observed market facts or causal findings.

## Manual Power BI rebuild (if needed)

1. Start a blank report. Go to **Home > Transform data**.
2. Choose **New source > Blank query**. Rename it `Sales`. Open Advanced Editor.
3. Paste `powerbi/Sales_PowerQuery.m`; change the placeholder Windows file path to the actual extracted `data/sales_raw.csv` path. Choose Done, then Close & Apply.
4. Add each measure from `powerbi/DAX_Measures.txt` with **New measure**. Apply currency (INR) to revenue, cost, profit and average order value; percentage to margin and share; whole number to order and unit counts.
5. Add the visuals and field roles:

| Visual | Fields |
|---|---|
| Card 1: Net sales | Total Revenue |
| Card 2: Gross profit | Gross Profit |
| Card 3: Gross margin | Gross Margin % |
| Card 4: Unique orders | Total Orders |
| Line chart | Month (X-axis); Total Revenue and Gross Profit (Y-axis); month ascending |
| Clustered bar chart | Region; Total Revenue and Gross Profit; sort revenue descending |
| Clustered bar chart | Category; Total Revenue; sort descending |
| Bar chart | Region; Gross Margin %; sort descending |
| Slicers | Region, Category, Month |

6. Use View > Themes to choose the supplied theme (optional). Use the HTML preview for layout and relative chart placement.
7. Confirm card totals match the audited KPI table with all filters cleared. Filter to South and check 2,490 orders and ₹7,62,761.32 revenue. Select a month and verify the monthly results against Excel; clear filters to recover totals.
8. Save the finished report as PBIX or PBIP. Take an original screenshot of the verified Power BI report for your portfolio.

## Reproduce the data and project sources

From the extracted project folder, with Python 3 installed:

```bash
python analysis/build_data.py
python analysis/build_powerbi.py
python analysis/build_preview.py
```

No Python package installation is necessary for those scripts. Rerunning them regenerates the source CSVs, controls, PBIP metadata and HTML dashboard. The Excel workbook is a separately generated analysis of the included clean CSV; if you change the synthetic data, refresh or rebuild its source table and summary ranges.

## References

- Microsoft Power BI Desktop projects: https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview
- Report project folders: https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report
- Semantic model project folder: https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset
- Microsoft PBIR authoring format: https://learn.microsoft.com/en-us/power-bi/developer/embedded/projects-enhanced-report-format
