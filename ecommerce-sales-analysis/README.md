# E-commerce Sales Analysis

> Independent portfolio project by **Adnan Younas** — Python Data Analyst.
> This is a self-directed practice project, not paid client work.

## Business problem

An online retailer wants to know where revenue actually comes from:
which months are strongest, which products earn the most, which export
markets matter, and whether customers come back. This project answers
those questions from a full year of real transaction data.

## Dataset & attribution

- **Online Retail** dataset, [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online+retail)
  (Chen, D. (2015), CC BY 4.0): 541,909 transaction rows from a
  UK-based online retailer, 1 Dec 2010 – 9 Dec 2011.
- The 23 MB source file is not stored in this repo; `analysis.py`
  downloads it automatically from UCI on first run.

## What the script does (`analysis.py`)

1. Downloads/loads the dataset and audits it.
2. Cleans it with a written log: removes 9,288 cancelled-order rows
   (invoice numbers starting with "C"), 2,517 rows with non-positive
   quantity/price, and 5,226 exact duplicates — leaving **524,878**
   analysable rows. The 132,186 rows without a `CustomerID` are kept
   for revenue analysis but excluded from customer-level metrics.
3. Computes revenue (`Quantity × UnitPrice`), monthly trend, top
   products (postage/manual lines excluded from the product ranking),
   top export markets, average order value and repeat-customer rate.
4. Exports summary CSVs + `outputs/summary.json` and three charts.

## Key findings (from the actual run)

- Total revenue: **£10,642,110.80** across **19,960 orders** and
  **5,572,420 units** sold; average order value **£533.17**
  (this retailer sells largely wholesale, hence the high basket size).
- Revenue is strongly seasonal: it climbs from Sep 2011 and peaks in
  **Nov 2011 at £1,503,866.78** — pre-Christmas wholesale ordering.
  (Dec 2011 is a partial month; data ends 9 Dec.)
- Top product: **REGENCY CAKESTAND 3 TIER** (£174,156.54), followed by
  PAPER CRAFT , LITTLE BIRDIE (£168,469.60) and WHITE HANGING HEART
  T-LIGHT HOLDER (£106,236.72) — home/giftware dominates.
- The UK accounts for **84.6%** of revenue. Top export markets:
  Netherlands (£285,446.34), EIRE (£283,140.52), Germany (£228,678.40),
  France (£209,625.37) and Australia (£138,453.81), across 38 countries.
- Of 4,338 identified customers, **65.6%** ordered more than once —
  a loyal, repeat-driven customer base.

## Recommendations (based on the findings above)

- Plan stock and staffing around the Sep–Nov peak rather than spreading
  evenly across the year.
- Protect availability of the top giftware lines during the peak; a
  stock-out there costs the most revenue.
- The Netherlands, EIRE, Germany and France are the proven export
  markets to prioritise for any international marketing spend.
- With two-thirds of customers repeating, retention offers will likely
  outperform pure acquisition spend.

## Screenshots (actual outputs)

![Monthly revenue](images/monthly_revenue.png)
![Top products](images/top_products.png)
![Top export markets](images/top_export_markets.png)

## How to run

```bash
pip install -r requirements.txt
python analysis.py   # first run downloads the dataset from UCI (~23 MB)
```

## Tools

Python · Pandas · Matplotlib · OpenPyXL
