"""Generate a realistic SYNTHETIC business transaction dataset.

Independent portfolio project by Adnan Younas (Python Data Analyst).
All records are fabricated with a fixed random seed for reproducibility
— no real customer, employer or client data is used.

A controlled number of data-quality problems are planted (duplicates,
missing fields, invalid values, amount mismatches) so that
quality_check.py has real issues to detect. The planted counts are
printed here so detection results can be verified honestly.

Run:  python generate_data.py
Output: data/transactions.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
rng = np.random.default_rng(seed=7)  # fixed seed = reproducible

PRODUCTS = [
    ("Wireless Mouse", 2499), ("USB-C Cable", 899), ("Laptop Stand", 3499),
    ("Notebook A5", 350), ("Office Chair", 18999), ("Standing Desk", 32999),
    ("Water Bottle 1L", 1299), ("Backpack", 4499), ("Desk Organizer", 1799),
    ("Ballpoint Pen (Pack of 10)", 499),
]
PAYMENT_METHODS = ["Cash", "Card", "Bank Transfer", "Easypaisa", "JazzCash"]
STATUSES = ["Completed", "Completed", "Completed", "Pending", "Refunded"]


def main() -> None:
    DATA.mkdir(exist_ok=True)
    n = 1000
    picks = rng.integers(0, len(PRODUCTS), n)
    quantity = rng.integers(1, 10, n)
    unit_price = np.array([PRODUCTS[p][1] for p in picks], dtype=float)
    dates = pd.to_datetime("2026-01-01") + pd.to_timedelta(
        rng.integers(0, 180, n), unit="D")

    df = pd.DataFrame({
        "transaction_id": [f"TXN-{100001 + i}" for i in range(n)],
        "transaction_date": dates.strftime("%Y-%m-%d"),
        "customer_id": [f"CUST-{rng.integers(1, 301):04d}" for _ in range(n)],
        "product": [PRODUCTS[p][0] for p in picks],
        "quantity": quantity,
        "unit_price": unit_price,
        "total_amount": (quantity * unit_price).round(2),
        "currency": "PKR",
        "payment_method": rng.choice(PAYMENT_METHODS, n),
        "status": rng.choice(STATUSES, n),
    })

    planted = {}
    # 1) Duplicate transactions: 25 rows copied exactly (same ID)
    duplicates = df.sample(25, random_state=1)
    df = pd.concat([df, duplicates], ignore_index=True)
    planted["exact_duplicate_rows"] = 25

    # 2) Missing values: customer_id / payment_method blanked out
    idx = rng.choice(df.index, 30, replace=False)
    df.loc[idx, "customer_id"] = np.nan
    planted["missing_customer_id"] = 30
    idx = rng.choice(df.index, 15, replace=False)
    df.loc[idx, "payment_method"] = np.nan
    planted["missing_payment_method"] = 15

    # 3) Amount mismatches: total != quantity x unit_price
    idx = rng.choice(df.index, 40, replace=False)
    df.loc[idx, "total_amount"] = (
        df.loc[idx, "total_amount"] * rng.uniform(0.5, 1.8, len(idx))
    ).round(2)
    planted["amount_mismatches"] = 40

    # 4) Invalid values: negative/zero quantity, unknown status,
    #    wrong currency, future-dated transactions
    idx = rng.choice(df.index, 10, replace=False)
    df.loc[idx, "quantity"] = rng.choice([0, -1, -3], len(idx))
    planted["invalid_quantity"] = 10
    idx = rng.choice(df.index, 8, replace=False)
    df.loc[idx, "status"] = rng.choice(["Complete", "DONE", "unknown"], len(idx))
    planted["invalid_status"] = 8
    idx = rng.choice(df.index, 6, replace=False)
    df.loc[idx, "currency"] = rng.choice(["USD", "Rs", "pkr "], len(idx))
    planted["invalid_currency"] = 6
    idx = rng.choice(df.index, 5, replace=False)
    df.loc[idx, "transaction_date"] = "2027-03-15"  # future vs data period
    planted["future_dated"] = 5

    df = df.sample(frac=1, random_state=3).reset_index(drop=True)  # shuffle
    df.to_csv(DATA / "transactions.csv", index=False)
    print(f"Wrote {len(df)} synthetic transactions to {DATA / 'transactions.csv'}")
    print("Planted issues (for verification):", planted)


if __name__ == "__main__":
    main()
