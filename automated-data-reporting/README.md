# Automated Data Processing & Reporting

> Independent portfolio project by **Adnan Younas** — Python Data Analyst.
> This is a self-directed practice project, not paid client work.

## Business problem

When several branches or teams export sales data, every file looks
different: different column names, different date formats, duplicates
across files, missing values. Someone then spends hours merging them
by hand every week. This project automates that: drop the exports in a
folder, run one script, get one clean dataset plus ready-made reports.

## Sample data (synthetic)

`generate_sample_data.py` creates the sample inputs in `input/` —
clearly-labelled **synthetic** branch sales (Lahore, Karachi,
Islamabad), deliberately messy in realistic ways:

- Lahore: tidy headers, ISO dates, CSV.
- Karachi: headers like `Order ID` / `Qty` / `Store`, DD/MM/YYYY dates,
  branch names in ALL CAPS, CSV.
- Islamabad: headers like `Invoice No` / `Units Sold`, `05-Jan-2026`
  dates, Excel.
- 8 orders duplicated across branch exports; a few missing
  quantities/prices.

No real client or employer data is used. Point the script at your own
folder to use it on real exports.

## What the script does (`automation.py`)

1. Reads every `.csv` / `.xlsx` file in the input folder.
2. Standardises column names via an alias map (`Qty`, `Units Sold`,
   `Quantity` → `quantity`, etc.), parses mixed date formats, trims and
   title-cases text, and coerces numbers that arrive as text.
3. Removes unusable rows and duplicate order IDs, logging every count.
4. Merges everything and generates: `merged_clean_data.csv`,
   summary-by-branch and summary-by-category CSVs, a multi-sheet
   `sales_report.xlsx` (Clean Data / By Branch / By Category /
   Monthly by Branch / Top Products), `summary.json`, and a chart.

## Results on the sample data (from the actual run)

- 368 input rows → **358 clean orders** after removing 5 rows with
  missing quantity/price and 5 duplicate order IDs (3 of the 8 planted
  duplicates were already removed as missing-value rows).
- Total revenue (synthetic PKR): **16,221,938** for Jan–Jun 2026.
- Revenue by branch: Lahore 6,185,498 · Karachi 5,039,260 ·
  Islamabad 4,997,180.
- Furniture dominates revenue (13,288,487 of 16,221,938) because of
  high unit prices; top product is the Standing Desk (8,348,747).

## Screenshots (actual outputs)

![Monthly revenue by branch](images/monthly_revenue_by_branch.png)

## How to run

```bash
pip install -r requirements.txt
python generate_sample_data.py    # optional: recreate the sample inputs
python automation.py              # uses input/ -> outputs/
python automation.py --input-dir /path/to/exports --output-dir /path/to/reports
```

## Tools

Python · Pandas · Matplotlib · OpenPyXL
