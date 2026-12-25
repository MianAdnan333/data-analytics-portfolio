"""Automated Data Processing & Reporting.

Independent portfolio project by Adnan Younas (Python Data Analyst).

Reusable automation: point it at a folder of branch sales files
(CSV and/or Excel, with the messy headers, mixed date formats,
duplicates and missing values real exports usually have) and it will

  1. read every .csv / .xlsx file in the input folder,
  2. standardise column names, dates, text and numbers,
  3. remove duplicates and unusable rows (with a written log),
  4. merge everything into one clean dataset,
  5. generate summary reports (CSV + multi-sheet Excel) and a chart.

Sample input files live in input/ (see generate_sample_data.py — they
are clearly-labelled synthetic data, not real client data).

Run:  python automation.py [--input-dir input] [--output-dir outputs]
"""
import argparse
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parent
IMAGES = BASE / "images"
COLORS = ["#2563eb", "#f59e0b", "#10b981", "#ef4444", "#8b5cf6"]

# Different branches export the same fields under different names.
COLUMN_ALIASES = {
    "order_id": ["order_id", "order id", "orderid", "invoice_no", "invoice no"],
    "order_date": ["order_date", "order date", "date", "sale_date", "sale date"],
    "branch": ["branch", "store", "location", "branch_name"],
    "product": ["product", "product_name", "product name", "item", "item_name", "item name"],
    "category": ["category", "product_category", "product category", "dept", "department"],
    "quantity": ["quantity", "qty", "units", "units_sold", "units sold"],
    "unit_price": ["unit_price", "unit price", "price", "rate"],
    "customer": ["customer", "customer_name", "customer name", "client"],
}
ALIAS_TO_STANDARD = {
    alias: standard
    for standard, aliases in COLUMN_ALIASES.items() for alias in aliases
}


def standardise_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename = {}
    for col in df.columns:
        key = re.sub(r"\s+", " ", str(col).strip().lower())
        if key in ALIAS_TO_STANDARD:
            rename[col] = ALIAS_TO_STANDARD[key]
    return df.rename(columns=rename)


def read_input_files(input_dir: Path) -> tuple[list[pd.DataFrame], list[str]]:
    frames, files_read = [], []
    for path in sorted(input_dir.iterdir()):
        if path.suffix.lower() == ".csv":
            frame = pd.read_csv(path)
        elif path.suffix.lower() in (".xlsx", ".xls"):
            frame = pd.read_excel(path)
        else:
            continue
        frame = standardise_columns(frame)
        frame["source_file"] = path.name
        frames.append(frame)
        files_read.append(path.name)
        print(f"Read {path.name}: {len(frame)} rows")
    if not frames:
        raise SystemExit(f"No .csv/.xlsx files found in {input_dir}")
    return frames, files_read


def clean_merged(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    log = {"rows_before": int(len(df))}
    df = df.copy()

    # Text fields: trim whitespace, consistent capitalisation
    for col in ["branch", "product", "category", "customer"]:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip().str.title()

    # Dates arrive in mixed formats (2026-01-05, 05/01/2026, ...)
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce",
                                      dayfirst=True, format="mixed")
    log["rows_with_unparseable_date_removed"] = int(df["order_date"].isna().sum())
    df = df.dropna(subset=["order_date"])

    # Numbers sometimes arrive as text with commas / currency symbols
    for col in ["quantity", "unit_price"]:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(r"[^0-9.\-]", "", regex=True),
            errors="coerce",
        )
    log["rows_missing_quantity_or_price_removed"] = int(
        df[["quantity", "unit_price"]].isna().any(axis=1).sum()
    )
    df = df.dropna(subset=["quantity", "unit_price"])

    invalid = (df["quantity"] <= 0) | (df["unit_price"] <= 0)
    log["rows_with_non_positive_values_removed"] = int(invalid.sum())
    df = df[~invalid]

    # The same order can appear in two branch exports
    before = len(df)
    df = df.drop_duplicates(subset=["order_id"], keep="first")
    log["duplicate_order_ids_removed"] = int(before - len(df))

    df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)
    df = df.sort_values("order_date").reset_index(drop=True)
    log["rows_after"] = int(len(df))
    return df, log


def build_reports(df: pd.DataFrame, output_dir: Path) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()

    by_branch = (df.groupby("branch")
                   .agg(orders=("order_id", "count"),
                        units=("quantity", "sum"),
                        revenue=("revenue", "sum"))
                   .sort_values("revenue", ascending=False).round(2))
    by_category = (df.groupby("category")
                     .agg(orders=("order_id", "count"),
                          revenue=("revenue", "sum"))
                     .sort_values("revenue", ascending=False).round(2))
    by_month_branch = (df.groupby(["month", "branch"])["revenue"].sum()
                         .unstack(fill_value=0).round(2))
    top_products = (df.groupby("product")["revenue"].sum()
                      .sort_values(ascending=False).head(10).round(2))

    df.drop(columns=["month"]).to_csv(output_dir / "merged_clean_data.csv",
                                       index=False)
    by_branch.to_csv(output_dir / "summary_by_branch.csv")
    by_category.to_csv(output_dir / "summary_by_category.csv")
    with pd.ExcelWriter(output_dir / "sales_report.xlsx",
                        engine="openpyxl") as writer:
        df.drop(columns=["month"]).to_excel(writer, sheet_name="Clean Data",
                                             index=False)
        by_branch.to_excel(writer, sheet_name="By Branch")
        by_category.to_excel(writer, sheet_name="By Category")
        by_month_branch.to_excel(writer, sheet_name="Monthly by Branch")
        top_products.rename("revenue").to_excel(writer, sheet_name="Top Products")

    # Chart: monthly revenue trend per branch
    IMAGES.mkdir(exist_ok=True)
    plt.rcParams.update({"figure.dpi": 150, "axes.titlesize": 12})
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for i, branch in enumerate(by_month_branch.columns):
        ax.plot(by_month_branch.index, by_month_branch[branch],
                marker="o", label=branch, color=COLORS[i % len(COLORS)])
    ax.set_ylabel("Revenue")
    ax.set_title("Monthly revenue by branch")
    ax.legend()
    fig.autofmt_xdate(rotation=45)
    fig.tight_layout()
    fig.savefig(IMAGES / "monthly_revenue_by_branch.png")
    plt.close(fig)

    return {
        "total_orders": int(df["order_id"].nunique()),
        "total_revenue": round(float(df["revenue"].sum()), 2),
        "period_start": str(df["order_date"].min().date()),
        "period_end": str(df["order_date"].max().date()),
        "revenue_by_branch": {str(k): float(v) for k, v in by_branch["revenue"].items()},
        "revenue_by_category": {str(k): float(v) for k, v in by_category["revenue"].items()},
        "top_product": {
            "product": str(top_products.index[0]),
            "revenue": float(top_products.iloc[0]),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=BASE / "input")
    parser.add_argument("--output-dir", type=Path, default=BASE / "outputs")
    args = parser.parse_args()

    frames, files_read = read_input_files(args.input_dir)
    merged = pd.concat(frames, ignore_index=True)
    cleaned, cleaning_log = clean_merged(merged)
    findings = build_reports(cleaned, args.output_dir)

    summary = {"files_read": files_read, "cleaning_log": cleaning_log,
               "findings": findings}
    (args.output_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
