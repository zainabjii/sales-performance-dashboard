# Interview guide: Sales Performance & Profitability Dashboard

Use this for practice after opening and verifying the report in Power BI Desktop, then be ready to explain the work yourself.

## 60-second project explanation

"I built a sales and profitability dashboard for a simulated retail dataset. The raw CSV had 10,720 rows, including duplicate order IDs and invalid records. I standardized the text columns, fixed data types, removed invalid rows and duplicates, and calculated net revenue, cost and gross profit using Power Query. After cleaning, there were 10,400 unique orders across five regions. I created DAX measures for revenue, gross profit, gross margin and order count, and designed an interactive Power BI report with regional, category and month filters. I also cross-checked the results in Excel. The simulated sales revenue was ₹31.39 lakh and gross margin was 37.37%. South was the top-revenue and top-margin region, while Central's lower margin indicated an area for further analysis."

## Interview questions and answers

**Why Power BI?** It allows me to transform, model and visualize data in one workflow, then filter reports interactively. Excel helped me independently reconcile the results.

**What was your data grain?** One row per unique order. I counted distinct OrderID values, not the total raw rows.

**Why did you remove duplicates?** Duplicate order IDs would overstate net sales, cost, gross profit and count. The synthetic duplicates were exact copies, so retaining one was appropriate. With real data I would inspect conflicts before removing records.

**What is the difference between Power Query and DAX?** Power Query transforms data before or during refresh using M. DAX measures calculate values in the current report filter context.

**How did you calculate revenue?** Quantity multiplied by unit price, after deducting discount. I calculated cost separately using quantity times unit cost.

**What is gross margin?** Gross profit divided by net sales. Use DIVIDE to safely handle a zero denominator. It is not the average of per-order margins.

**Why did you use a line chart?** It communicates month-to-month trends. I used bar charts for region and product-category comparisons, and cards for KPI totals.

**How do slicers work?** They change the filter context used by measures and therefore update cards and charts. The report uses Region, Category and Month.

**Which business recommendation did you make?** Examine Central's product mix, discounts and costs because it has the lowest regional gross margin. Check how South manages cost and product mix before assuming one factor caused that difference.

**What are the limitations?** The data is synthetic, not a real company dataset. It excludes tax, shipping, returns and operating expenses, so the reported profit is gross profit rather than overall business net profit. The report is an educational portfolio demonstration.

## Practise before adding this project to a resume

- Open the raw CSV and identify at least one duplicate, invalid row and inconsistent region spelling.
- Recreate the Power Query steps and reconcile row counts.
- Explain each DAX measure without reading the script.
- Filter to South and check the totals; filter to one category and month.
- Add a new visual for average order value by category and explain the insight.
- Export a screenshot of your verified Power BI report and add it to a GitHub portfolio.
