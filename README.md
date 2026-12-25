# Data Analytics Portfolio — Adnan Younas

**Python Data Analyst | Data Cleaning | Web Scraping | Data Automation | Business Reporting**

I'm a Python Data Analyst with professional experience at Devsinc in
data analysis and processing, web scraping and automated data
collection, transaction/reservation data verification, data cleaning
and validation, structured reporting, and RPA workflow monitoring.

This repository contains five independent portfolio projects. Each one
is a complete, runnable demonstration of a service I offer — with real
or clearly-labelled synthetic data, documented cleaning decisions, and
results taken from actual script runs. These are self-directed
portfolio projects, not paid client work, and no confidential employer
or client data is used anywhere.

## Projects

### 1. [Data Cleaning & Exploratory Data Analysis](data-cleaning-eda/)
Documented cleaning workflow (missing values, duplicates, feature
engineering) plus EDA with visualisations on the public Titanic
passenger dataset (891 records).
**Highlight:** survival was 63.0% in 1st class vs 24.2% in 3rd class.
*Python · Pandas · Matplotlib*

![Survival by class](data-cleaning-eda/images/survival_by_class.png)

### 2. [E-commerce Sales Analysis](ecommerce-sales-analysis/)
Revenue, seasonality, top products, export markets and repeat-customer
analysis on the UCI Online Retail dataset — 541,909 real transactions
from a UK online retailer.
**Highlight:** £10.64M revenue, peaking in Nov 2011 (£1.50M) ahead of
Christmas; 65.6% of identified customers ordered more than once.
*Python · Pandas · Matplotlib · OpenPyXL*

![Monthly revenue](ecommerce-sales-analysis/images/monthly_revenue.png)

### 3. [Python Web Scraping & Data Collection](web-scraping-data-collection/)
Responsible scraping pipeline (robots.txt check, rate limiting, retries
with backoff, validation, deduplication) delivering clean CSV + Excel.
Target: books.toscrape.com, a site built for scraping practice.
**Highlight:** 100 books collected and validated, prices £10.16–£58.11.
*Python · Requests · BeautifulSoup · Pandas*

![Price distribution](web-scraping-data-collection/images/price_distribution.png)

### 4. [Automated Data Processing & Reporting](automated-data-reporting/)
Reusable automation that merges messy branch exports (CSV + Excel,
different headers and date formats), standardises and deduplicates
them, and generates summary reports automatically.
**Highlight:** 368 messy input rows → 358 clean orders plus a
multi-sheet Excel report, in one run.
*Python · Pandas · Matplotlib · OpenPyXL*

![Monthly revenue by branch](automated-data-reporting/images/monthly_revenue_by_branch.png)

### 5. [Business Transaction Data Quality Analysis](transaction-data-quality/)
Automated quality checks on business transactions — duplicates,
missing/invalid values, amount mismatches (`qty × price ≠ total`),
suspicious outliers — with a full exception report.
**Highlight:** 155 of 1,025 synthetic records flagged; PKR 1,001,184.46
of mismatch value that would have misstated revenue.
*Python · Pandas · Matplotlib · OpenPyXL*

![Issues by type](transaction-data-quality/images/issues_by_type.png)

## How to run any project

```bash
cd <project-folder>
pip install -r requirements.txt
python <script>.py        # see each project's README for the exact command
```

Every project folder contains its own README (business problem,
dataset source/attribution, method, real results, screenshots),
`requirements.txt`, sample input/output files, and chart images
generated from actual runs.

## Contact

- GitHub: [github.com/MianAdnan333](https://github.com/MianAdnan333)
- LinkedIn: [linkedin.com/in/mian-adnan-a811a6270](https://www.linkedin.com/in/mian-adnan-a811a6270)
- Fiverr: [fiverr.com/mianadnan001](https://www.fiverr.com/mianadnan001)
