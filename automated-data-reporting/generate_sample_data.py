"""Generate the synthetic sample input files in input/.

The sample data is deliberately messy — different column names per
branch, mixed date formats, duplicate orders across files, missing
values — so automation.py has something realistic to clean.
This is synthetic demo data, NOT real client/employer data.

Run:  python generate_sample_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
INPUT = BASE / "input"
rng = np.random.default_rng(seed=42)  # fixed seed = reproducible

PRODUCTS = [
    ("Wireless Mouse", "Electronics", 2499), ("USB-C Cable", "Electronics", 899),
    ("Laptop Stand", "Electronics", 3499), ("Notebook A5", "Stationery", 350),
    ("Ballpoint Pen (Pack of 10)", "Stationery", 499),
    ("Desk Organizer", "Office Supplies", 1799),
    ("Office Chair", "Furniture", 18999), ("Standing Desk", "Furniture", 32999),
    ("Water Bottle 1L", "Lifestyle", 1299), ("Backpack", "Lifestyle", 4499),
]
CUSTOMERS = ["Ahmed Traders", "City Mart", "Tech Solutions Ltd", "Green Grocers",
             "Hotel Pearl", "Bright School", "Metro Pharmacy", "Walk-in Customer"]


def make_orders(branch: str, start_id: int, count: int) -> pd.DataFrame:
    picks = rng.integers(0, len(PRODUCTS), count)
    dates = pd.to_datetime("2026-01-01") + pd.to_timedelta(
        rng.integers(0, 180, count), unit="D")
    return pd.DataFrame({
        "order_id": [f"ORD-{start_id + i:04d}" for i in range(count)],
        "order_date": dates,
        "branch": branch,
        "product": [PRODUCTS[p][0] for p in picks],
        "category": [PRODUCTS[p][1] for p in picks],
        "quantity": rng.integers(1, 12, count),
        "unit_price": [PRODUCTS[p][2] for p in picks],
        "customer": rng.choice(CUSTOMERS, count),
    })


def main() -> None:
    INPUT.mkdir(exist_ok=True)
    lahore = make_orders("Lahore", 1001, 140)
    karachi = make_orders("Karachi", 2001, 120)
    islamabad = make_orders("Islamabad", 3001, 100)

    # --- Introduce realistic mess -------------------------------------
    # 1) 8 Lahore orders also appear in the Karachi export (duplicates)
    karachi = pd.concat([karachi, lahore.head(8)], ignore_index=True)
    # 2) A few missing quantities / prices and one bad date
    lahore.loc[lahore.index[5:8], "quantity"] = np.nan
    islamabad.loc[islamabad.index[3:5], "unit_price"] = np.nan

    # --- Export each branch the way that branch actually does it ------
    # Lahore: tidy headers, ISO dates, CSV
    lahore_out = lahore.copy()
    lahore_out["order_date"] = lahore_out["order_date"].dt.strftime("%Y-%m-%d")
    lahore_out.to_csv(INPUT / "lahore_sales.csv", index=False)

    # Karachi: different header names, DD/MM/YYYY dates, CSV
    karachi_out = karachi.rename(columns={
        "order_id": "Order ID", "order_date": "Date", "branch": "Store",
        "product": "Item Name", "category": "Department",
        "quantity": "Qty", "unit_price": "Price", "customer": "Client",
    }).copy()
    karachi_out["Date"] = pd.to_datetime(karachi_out["Date"]).dt.strftime("%d/%m/%Y")
    karachi_out["Store"] = karachi_out["Store"].str.upper()  # shouting caps
    karachi_out.to_csv(INPUT / "karachi_sales.csv", index=False)

    # Islamabad: Excel file, yet another header style
    islamabad_out = islamabad.rename(columns={
        "order_id": "Invoice No", "order_date": "Sale Date",
        "branch": "Location", "product": "Product Name",
        "category": "Product Category", "quantity": "Units Sold",
        "unit_price": "Rate", "customer": "Customer Name",
    }).copy()
    islamabad_out["Sale Date"] = islamabad_out["Sale Date"].dt.strftime("%d-%b-%Y")
    islamabad_out.to_excel(INPUT / "islamabad_sales.xlsx", index=False)

    print(f"Wrote sample inputs to {INPUT}: "
          f"{len(lahore_out)} + {len(karachi_out)} + {len(islamabad_out)} rows")


if __name__ == "__main__":
    main()
