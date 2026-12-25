"""E-commerce Sales Analysis — UCI Online Retail dataset.

Independent portfolio project by Adnan Younas (Python Data Analyst).
Dataset: "Online Retail" from the UCI Machine Learning Repository —
real transactions of a UK-based online retailer, Dec 2010 to Dec 2011.
Source: https://archive.ics.uci.edu/dataset/352/online+retail
(CC BY 4.0; see README.md for full attribution.)

The script downloads the dataset automatically on first run if it is
not already present in data/.

Run:  python analysis.py
Outputs: outputs/*.csv, outputs/summary.json, images/*.png
"""
import io
import json
import urllib.request
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
XLSX = DATA_DIR / "Online Retail.xlsx"
ZIP_URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
IMAGES = BASE / "images"
OUTPUTS = BASE / "outputs"
COLORS = ["#2563eb", "#f59e0b", "#10b981", "#ef4444", "#8b5cf6"]


def ensure_dataset() -> Path:
    """Use the local copy if present; otherwise download from UCI."""
    if XLSX.exists():
        return XLSX
    zip_path = DATA_DIR / "online_retail.zip"
    DATA_DIR.mkdir(exist_ok=True)
    if not zip_path.exists():
        print(f"Downloading dataset from {ZIP_URL} ...")
        urllib.request.urlretrieve(ZIP_URL, zip_path)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(DATA_DIR)
    return XLSX


def load_and_clean() -> tuple[pd.DataFrame, dict]:
    raw = pd.read_excel(ensure_dataset())
    report = {"rows_before": int(len(raw))}
    df = raw.copy()

    # Cancelled orders have invoice numbers starting with "C"
    cancelled = df["InvoiceNo"].astype(str).str.startswith("C")
    report["cancelled_rows_removed"] = int(cancelled.sum())
    df = df[~cancelled]

    # Returns / data errors: non-positive quantity or price
    invalid = (df["Quantity"] <= 0) | (df["UnitPrice"] <= 0)
    report["non_positive_qty_or_price_removed"] = int(invalid.sum())
    df = df[~invalid]

    # Rows without a product description cannot be analysed by product
    report["missing_description_removed"] = int(df["Description"].isna().sum())
    df = df.dropna(subset=["Description"])
    df["Description"] = df["Description"].str.strip()

    report["duplicate_rows_removed"] = int(df.duplicated().sum())
    df = df.drop_duplicates()

    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    df["Month"] = df["InvoiceDate"].dt.to_period("M").dt.to_timestamp()

    report["rows_after"] = int(len(df))
    report["rows_missing_customer_id"] = int(df["CustomerID"].isna().sum())
    return df, report


def analyse(df: pd.DataFrame) -> dict:
    monthly = df.groupby("Month")["Revenue"].sum()
    # Dec 2011 is a partial month in this dataset (data ends 9 Dec),
    # so the "best month" is judged on complete months only.
    complete_monthly = monthly.iloc[:-1] if len(monthly) > 1 else monthly

    # Postage/manual adjustment lines are not merchandise, so they are
    # excluded from the product ranking (but kept in total revenue).
    merchandise = df[~df["Description"].str.contains(
        "POSTAGE|^Manual$", case=False, regex=True)]
    top_products = (merchandise.groupby("Description")["Revenue"].sum()
                      .sort_values(ascending=False).head(10))
    top_countries = (df[df["Country"] != "United Kingdom"]
                     .groupby("Country")["Revenue"].sum()
                     .sort_values(ascending=False).head(5))

    known = df.dropna(subset=["CustomerID"])
    orders_per_customer = known.groupby("CustomerID")["InvoiceNo"].nunique()
    repeat_customers = int((orders_per_customer > 1).sum())

    findings = {
        "period_start": str(df["InvoiceDate"].min().date()),
        "period_end": str(df["InvoiceDate"].max().date()),
        "total_revenue_gbp": round(float(df["Revenue"].sum()), 2),
        "total_orders": int(df["InvoiceNo"].nunique()),
        "total_units_sold": int(df["Quantity"].sum()),
        "unique_products": int(df["StockCode"].nunique()),
        "countries_served": int(df["Country"].nunique()),
        "uk_revenue_share_pct": round(
            float(df[df.Country == "United Kingdom"]["Revenue"].sum()
                  / df["Revenue"].sum() * 100), 1),
        "average_order_value_gbp": round(
            float(df.groupby("InvoiceNo")["Revenue"].sum().mean()), 2),
        "best_complete_month": {
            "month": str(complete_monthly.idxmax().date())[:7],
            "revenue_gbp": round(float(complete_monthly.max()), 2),
        },
        "top_product": {
            "description": str(top_products.index[0]),
            "revenue_gbp": round(float(top_products.iloc[0]), 2),
        },
        "top_5_export_markets": {
            str(k): round(float(v), 2) for k, v in top_countries.items()
        },
        "identified_customers": int(known["CustomerID"].nunique()),
        "repeat_customers": repeat_customers,
        "repeat_customer_rate_pct": round(
            repeat_customers / max(known["CustomerID"].nunique(), 1) * 100, 1),
    }

    # Save the tables behind the charts as CSVs
    OUTPUTS.mkdir(exist_ok=True)
    monthly.rename("Revenue").to_csv(OUTPUTS / "monthly_revenue.csv")
    top_products.rename("Revenue").to_csv(OUTPUTS / "top_products.csv")
    top_countries.rename("Revenue").to_csv(OUTPUTS / "top_export_markets.csv")
    return findings


def make_charts(df: pd.DataFrame) -> None:
    IMAGES.mkdir(exist_ok=True)
    plt.rcParams.update({"figure.dpi": 150, "axes.titlesize": 12})

    monthly = df.groupby("Month")["Revenue"].sum()
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(monthly.index, monthly.values, marker="o", color=COLORS[0])
    ax.fill_between(monthly.index, monthly.values, alpha=0.15, color=COLORS[0])
    ax.set_ylabel("Revenue (£)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"£{v/1000:,.0f}k"))
    ax.set_title("Monthly revenue (Dec 2011 is a partial month)")
    fig.autofmt_xdate(rotation=45)
    fig.tight_layout(); fig.savefig(IMAGES / "monthly_revenue.png"); plt.close(fig)

    merchandise = df[~df["Description"].str.contains(
        "POSTAGE|^Manual$", case=False, regex=True)]
    top_products = (merchandise.groupby("Description")["Revenue"].sum()
                      .sort_values(ascending=True).tail(10))
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(top_products.index, top_products.values, color=COLORS[1])
    ax.set_xlabel("Revenue (£)")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"£{v/1000:,.0f}k"))
    ax.set_title("Top 10 products by revenue")
    fig.tight_layout(); fig.savefig(IMAGES / "top_products.png"); plt.close(fig)

    top_countries = (df[df["Country"] != "United Kingdom"]
                     .groupby("Country")["Revenue"].sum()
                     .sort_values(ascending=True).tail(8))
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(top_countries.index, top_countries.values, color=COLORS[2])
    ax.set_xlabel("Revenue (£)")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"£{v/1000:,.0f}k"))
    ax.set_title("Top export markets (excluding United Kingdom)")
    fig.tight_layout(); fig.savefig(IMAGES / "top_export_markets.png"); plt.close(fig)


def main() -> None:
    df, cleaning = load_and_clean()
    findings = analyse(df)
    make_charts(df)
    summary = {"cleaning": cleaning, "findings": findings}
    (OUTPUTS / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
