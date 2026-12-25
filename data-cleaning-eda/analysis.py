"""Data Cleaning & Exploratory Data Analysis — Titanic passenger dataset.

Independent portfolio project by Adnan Younas (Python Data Analyst).
Dataset: Titanic passenger list (891 passengers), a widely used public
dataset originally compiled from Encyclopaedia Titanica records and
distributed via Kaggle / Data Science Dojo. See README.md for attribution.

Run:  python analysis.py
Outputs: outputs/cleaned_titanic.csv, outputs/summary.json, images/*.png
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).resolve().parent
DATA_FILE = BASE / "data" / "titanic.csv"
IMAGES = BASE / "images"
OUTPUTS = BASE / "outputs"
COLORS = ["#2563eb", "#f59e0b", "#10b981", "#ef4444", "#8b5cf6"]


def load_data() -> pd.DataFrame:
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"{DATA_FILE} not found. Download titanic.csv (see README) into data/."
        )
    return pd.read_csv(DATA_FILE)


def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean missing values / duplicates and engineer simple features.

    Returns the cleaned frame plus a report dict so every cleaning
    decision is documented with real counts.
    """
    report = {"rows_before": int(len(df))}
    df = df.copy()

    report["missing_before"] = {
        col: int(n) for col, n in df.isna().sum().items() if n > 0
    }

    # 1) Exact duplicate rows
    report["duplicate_rows_removed"] = int(df.duplicated().sum())
    df = df.drop_duplicates()

    # 2) Cabin is missing for most passengers -> keep as a yes/no flag
    df["HasCabin"] = df["Cabin"].notna().astype(int)
    df = df.drop(columns=["Cabin"])

    # 3) Age: fill with the median age of the same class + sex group
    #    (more realistic than one overall median).
    df["Age"] = df.groupby(["Pclass", "Sex"])["Age"].transform(
        lambda s: s.fillna(s.median())
    )
    df["Age"] = df["Age"].fillna(df["Age"].median())

    # 4) Embarked: only a couple missing -> fill with the most common port
    df["Embarked"] = df["Embarked"].fillna(df["Embarked"].mode()[0])

    # 5) Fare: fill any gaps with the median fare of that ticket class
    df["Fare"] = df.groupby("Pclass")["Fare"].transform(
        lambda s: s.fillna(s.median())
    )

    # 6) Standardise text fields
    df["Sex"] = df["Sex"].str.strip().str.lower()
    df["Embarked"] = df["Embarked"].str.strip().str.upper()

    # 7) Simple, explainable features
    df["FamilySize"] = df["SibSp"] + df["Parch"] + 1
    df["IsAlone"] = (df["FamilySize"] == 1).astype(int)
    df["AgeGroup"] = pd.cut(
        df["Age"], bins=[0, 12, 18, 35, 55, 120],
        labels=["Child (0-12)", "Teen (13-18)", "Adult (19-35)",
                "Middle-aged (36-55)", "Senior (56+)"],
    )

    report["rows_after"] = int(len(df))
    report["missing_after"] = int(df.isna().sum().sum())
    return df, report


def explore(df: pd.DataFrame) -> dict:
    """Compute the headline findings used in the README insights report."""
    def rate(group_col):
        return (df.groupby(group_col, observed=True)["Survived"].mean() * 100).round(1)

    return {
        "passengers": int(len(df)),
        "overall_survival_rate_pct": round(float(df["Survived"].mean() * 100), 1),
        "survival_by_class_pct": {str(k): float(v) for k, v in rate("Pclass").items()},
        "survival_by_sex_pct": {str(k): float(v) for k, v in rate("Sex").items()},
        "survival_by_age_group_pct": {
            str(k): float(v) for k, v in rate("AgeGroup").items()
        },
        "survival_alone_vs_family_pct": {
            "alone": round(float(df[df.IsAlone == 1]["Survived"].mean() * 100), 1),
            "with_family": round(float(df[df.IsAlone == 0]["Survived"].mean() * 100), 1),
        },
        "median_age": float(df["Age"].median()),
        "median_fare_by_class": {
            str(k): round(float(v), 2)
            for k, v in df.groupby("Pclass")["Fare"].median().items()
        },
        "passengers_by_class": {
            str(k): int(v) for k, v in df["Pclass"].value_counts().sort_index().items()
        },
        "passengers_by_embarked": {
            str(k): int(v) for k, v in df["Embarked"].value_counts().items()
        },
    }


def make_charts(df: pd.DataFrame) -> None:
    IMAGES.mkdir(exist_ok=True)
    plt.rcParams.update({"figure.dpi": 150, "axes.titlesize": 12})

    # Survival rate by ticket class
    by_class = df.groupby("Pclass")["Survived"].mean() * 100
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar([f"Class {i}" for i in by_class.index], by_class.values, color=COLORS[:3])
    ax.set_ylabel("Survival rate (%)")
    ax.set_title("Survival rate by ticket class")
    for i, v in enumerate(by_class.values):
        ax.text(i, v + 1, f"{v:.1f}%", ha="center", fontsize=10)
    ax.set_ylim(0, max(by_class.values) * 1.2)
    fig.tight_layout(); fig.savefig(IMAGES / "survival_by_class.png"); plt.close(fig)

    # Survival rate by sex
    by_sex = df.groupby("Sex")["Survived"].mean() * 100
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar([s.title() for s in by_sex.index], by_sex.values, color=COLORS[3:5])
    ax.set_ylabel("Survival rate (%)")
    ax.set_title("Survival rate by sex")
    for i, v in enumerate(by_sex.values):
        ax.text(i, v + 1, f"{v:.1f}%", ha="center", fontsize=10)
    ax.set_ylim(0, max(by_sex.values) * 1.2)
    fig.tight_layout(); fig.savefig(IMAGES / "survival_by_sex.png"); plt.close(fig)

    # Age distribution, split by survival
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(df[df.Survived == 0]["Age"], bins=25, alpha=0.7,
            label="Did not survive", color=COLORS[3])
    ax.hist(df[df.Survived == 1]["Age"], bins=25, alpha=0.7,
            label="Survived", color=COLORS[2])
    ax.set_xlabel("Age (years)"); ax.set_ylabel("Passengers")
    ax.set_title("Age distribution by survival")
    ax.legend()
    fig.tight_layout(); fig.savefig(IMAGES / "age_distribution.png"); plt.close(fig)

    # Fare distribution by class (log scale: fares are very skewed)
    fig, ax = plt.subplots(figsize=(6, 4))
    data = [df[df.Pclass == c]["Fare"] for c in (1, 2, 3)]
    ax.boxplot(data, labels=["Class 1", "Class 2", "Class 3"])
    ax.set_yscale("log")
    ax.set_ylabel("Fare (log scale)")
    ax.set_title("Ticket fare by class")
    fig.tight_layout(); fig.savefig(IMAGES / "fare_by_class.png"); plt.close(fig)


def main() -> None:
    OUTPUTS.mkdir(exist_ok=True)
    raw = load_data()
    cleaned, cleaning_report = clean_data(raw)
    findings = explore(cleaned)
    make_charts(cleaned)

    cleaned.to_csv(OUTPUTS / "cleaned_titanic.csv", index=False)
    summary = {"cleaning": cleaning_report, "findings": findings}
    (OUTPUTS / "summary.json").write_text(json.dumps(summary, indent=2))

    print(json.dumps(summary, indent=2))
    print(f"\nCleaned data -> {OUTPUTS / 'cleaned_titanic.csv'}")
    print(f"Charts -> {IMAGES}")


if __name__ == "__main__":
    main()
