# Data Cleaning & Exploratory Data Analysis

> Independent portfolio project by **Adnan Younas** — Python Data Analyst.
> This is a self-directed practice project, not paid client work.

## Business problem

Raw datasets are rarely analysis-ready: values are missing, fields are
inconsistent, and some columns are too incomplete to use. This project
demonstrates a complete, documented cleaning workflow — audit the data,
fix each problem with a stated reason, then explore the cleaned data
and report findings a non-technical reader can act on.

## Dataset & attribution

- **Titanic passenger dataset** (891 passengers, 12 columns) — a widely
  used public dataset compiled from Encyclopaedia Titanica passenger
  records, distributed via [Kaggle](https://www.kaggle.com/c/titanic)
  and the [Data Science Dojo datasets repository](https://github.com/datasciencedojo/datasets).
- A copy is included at `data/titanic.csv` so the project runs offline.

## What the script does (`analysis.py`)

1. **Audits** the raw data: row count, missing values per column, duplicates.
2. **Cleans** with documented decisions:
   - `Cabin` was missing for 687 of 891 passengers (77%), so it is kept
     only as a `HasCabin` yes/no flag instead of inventing cabin numbers.
   - Missing `Age` (177 values) is filled with the median age of the
     same ticket-class + sex group — more realistic than one global median.
   - Missing `Embarked` (2 values) is filled with the most common port.
   - Text fields are standardised; `FamilySize`, `IsAlone` and
     `AgeGroup` features are derived.
3. **Explores** survival patterns by class, sex, age group and family size.
4. **Exports** `outputs/cleaned_titanic.csv`, `outputs/summary.json`
   and four charts in `images/`.

## Key findings (from the actual run)

- Overall survival rate: **38.4%** of 891 passengers.
- Ticket class mattered greatly: survival was **63.0%** in 1st class,
  **47.3%** in 2nd class and **24.2%** in 3rd class.
- **74.2%** of female passengers survived vs **18.9%** of male passengers.
- Children (0–12) had the highest survival by age group (**58.0%**);
  seniors (56+) the lowest (**30.0%**).
- Passengers travelling with family survived at **50.6%**, vs **30.4%**
  for those travelling alone.
- Median fare was £60.29 in 1st class vs £8.05 in 3rd class — the fare
  gap mirrors the survival gap.

## Screenshots (actual outputs)

![Survival by class](images/survival_by_class.png)
![Survival by sex](images/survival_by_sex.png)
![Age distribution](images/age_distribution.png)
![Fare by class](images/fare_by_class.png)

## How to run

```bash
pip install -r requirements.txt
python analysis.py
```

## Tools

Python · Pandas · Matplotlib
