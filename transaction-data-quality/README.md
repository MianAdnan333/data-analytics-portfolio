# Business Transaction Data Quality Analysis

> Independent portfolio project by **Adnan Younas** — Python Data Analyst.
> This is a self-directed practice project, not paid client work.

## Business problem

Transaction data feeds invoicing, reporting and reconciliation — so a
duplicate record, a wrong total or an invalid status quietly becomes a
wrong business decision. This project builds an automated data-quality
check that flags every problematic record, explains *why* it was
flagged, and produces an exception report a finance/ops team can work
through.

## Dataset (synthetic, labelled)

`generate_data.py` creates **1,025 synthetic transactions** (Jan–Jun
2026, PKR, fixed random seed) with a controlled number of planted
problems — 25 exact duplicates, 30 missing customer IDs, 15 missing
payment methods, 40 amount mismatches, 10 invalid quantities, 8 invalid
statuses, 6 invalid currencies, 5 future-dated records — so detection
can be verified honestly. No real business data is used.

## What the script does (`quality_check.py`)

Checks every record for:

1. Exact duplicate rows and duplicate transaction IDs
2. Missing `customer_id` / `payment_method`
3. Invalid values: quantity or price ≤ 0, status outside
   {Completed, Pending, Refunded}, currency ≠ PKR, future-dated records
4. **Amount mismatches**: `total_amount ≠ quantity × unit_price`
5. Suspicious amounts: per-product IQR outliers (a desk legitimately
   costs more than a notebook, so the threshold is per product)

Outputs: `outputs/exception_report.csv` (every flagged record with its
issues listed), `outputs/data_quality_report.xlsx` (Issue Summary /
Exceptions / Clean Records sheets), `outputs/summary.json`, two charts.

## Results (from the actual run)

- **155 of 1,025 records flagged (15.1%)**; 870 records fully clean;
  16 records had more than one issue.
- Issues found: 49 amount mismatches, 42 records involved in exact
  duplicates (both copies are flagged), 30 missing customer IDs,
  15 missing payment methods, 10 invalid quantities, 8 duplicate
  transaction IDs, 8 invalid statuses, 6 invalid currencies,
  5 future-dated records, 1 per-product amount outlier.
- Detected mismatches (49) exceed the 40 planted ones because
  duplicated and quantity-corrupted records also break the
  `qty × price = total` rule — the checker reports what is actually
  inconsistent, not just what was planted.
- Total absolute mismatch value: **PKR 1,001,184.46** — the amount that
  would misstate revenue if the data were used unchecked.

## Screenshots (actual outputs)

![Issues by type](images/issues_by_type.png)
![Amount distribution](images/amount_distribution.png)

## How to run

```bash
pip install -r requirements.txt
python generate_data.py
python quality_check.py
```

## Tools

Python · Pandas · Matplotlib · OpenPyXL
