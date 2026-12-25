"""Python Web Scraping & Data Collection — books.toscrape.com.

Independent portfolio project by Adnan Younas (Python Data Analyst).

Target site: https://books.toscrape.com — a demo bookstore created
specifically for scraping practice. It has no robots.txt restrictions
(the file returns 404) and its content is fictional catalogue data.

Responsible-scraping practices used here:
  * Identify ourselves with a clear User-Agent.
  * Check robots.txt before scraping and obey it.
  * Wait between requests (default 1 second) — never hammer a server.
  * Only collect public catalogue fields; no login, no personal data.
  * Retry politely with backoff; stop cleanly on repeated failures.

Run:  python scraper.py [--pages 5] [--delay 1.0]
Outputs: outputs/books.csv, outputs/books.xlsx,
         outputs/summary.json, images/*.png
"""
import argparse
import json
import time
import urllib.robotparser
from pathlib import Path
from urllib.parse import urljoin

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE = Path(__file__).resolve().parent
IMAGES = BASE / "images"
OUTPUTS = BASE / "outputs"
SITE = "https://books.toscrape.com/"
USER_AGENT = "AdnanYounas-PortfolioScraper/1.0 (educational portfolio project)"
RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
COLORS = ["#2563eb", "#f59e0b", "#10b981", "#ef4444", "#8b5cf6"]


def robots_allows(url: str) -> bool:
    """Return True if robots.txt permits fetching `url` (or doesn't exist)."""
    parser = urllib.robotparser.RobotFileParser()
    parser.set_url(urljoin(SITE, "robots.txt"))
    try:
        parser.read()
    except Exception:
        return True  # No readable robots.txt -> no stated restrictions.
    return parser.can_fetch(USER_AGENT, url)


def fetch(session: requests.Session, url: str, retries: int = 3) -> str | None:
    """GET a page with polite retries; return HTML or None on failure."""
    for attempt in range(1, retries + 1):
        try:
            response = session.get(url, timeout=20)
            response.raise_for_status()
            return response.text
        except requests.RequestException as exc:
            print(f"  attempt {attempt}/{retries} failed for {url}: {exc}")
            if attempt < retries:
                time.sleep(2 * attempt)  # backoff: 2s, 4s
    return None


def parse_listing_page(html: str, page_url: str) -> list[dict]:
    """Extract one record per book from a catalogue listing page."""
    soup = BeautifulSoup(html, "html.parser")
    records = []
    for card in soup.select("article.product_pod"):
        title_link = card.select_one("h3 a")
        price_text = card.select_one("p.price_color").get_text(strip=True)
        rating_class = card.select_one("p.star-rating")["class"]
        rating_word = next((c for c in rating_class if c in RATING_WORDS), None)
        availability = card.select_one("p.availability").get_text(strip=True)
        records.append({
            "title": title_link["title"].strip(),
            # Prices look like "£51.77" (sometimes with encoding artefacts)
            "price_gbp": float(price_text.replace("£", "").replace("Â", "").strip()),
            "rating_stars": RATING_WORDS.get(rating_word),
            "availability": availability,
            "product_url": urljoin(page_url, title_link["href"]),
        })
    return records


def scrape(pages: int, delay: float) -> pd.DataFrame:
    if not robots_allows(SITE):
        raise SystemExit("robots.txt disallows scraping this site. Aborting.")

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    all_records: list[dict] = []

    for page in range(1, pages + 1):
        url = urljoin(SITE, f"catalogue/page-{page}.html")
        print(f"Scraping page {page}/{pages}: {url}")
        html = fetch(session, url)
        if html is None:
            print(f"  Skipping page {page} after repeated failures.")
            continue
        records = parse_listing_page(html, url)
        print(f"  Found {len(records)} books")
        all_records.extend(records)
        if page < pages:
            time.sleep(delay)  # rate-limit ourselves

    return pd.DataFrame(all_records)


def clean_and_validate(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    report = {"records_scraped": int(len(df))}
    df = df.copy()
    df["title"] = df["title"].str.strip()
    df["availability"] = df["availability"].str.strip()

    # Validation rules: a usable record needs a title, a positive
    # price and a 1-5 star rating.
    valid = (
        df["title"].notna() & (df["title"] != "")
        & (df["price_gbp"] > 0)
        & df["rating_stars"].between(1, 5)
    )
    report["invalid_records_removed"] = int((~valid).sum())
    df = df[valid]

    report["duplicate_records_removed"] = int(
        df.duplicated(subset=["title", "product_url"]).sum()
    )
    df = df.drop_duplicates(subset=["title", "product_url"])
    df = df.sort_values("title").reset_index(drop=True)
    report["records_after_cleaning"] = int(len(df))
    return df, report


def summarise(df: pd.DataFrame) -> dict:
    by_rating = df.groupby("rating_stars").agg(
        books=("title", "count"), avg_price=("price_gbp", "mean")
    ).round(2)
    return {
        "books_collected": int(len(df)),
        "price_min_gbp": float(df["price_gbp"].min()),
        "price_max_gbp": float(df["price_gbp"].max()),
        "price_mean_gbp": round(float(df["price_gbp"].mean()), 2),
        "price_median_gbp": round(float(df["price_gbp"].median()), 2),
        "average_rating_stars": round(float(df["rating_stars"].mean()), 2),
        "in_stock": int((df["availability"] == "In stock").sum()),
        "most_expensive_book": {
            "title": str(df.loc[df["price_gbp"].idxmax(), "title"]),
            "price_gbp": float(df["price_gbp"].max()),
        },
        "books_and_avg_price_by_rating": {
            str(k): {"books": int(v.books), "avg_price_gbp": float(v.avg_price)}
            for k, v in by_rating.iterrows()
        },
    }


def make_charts(df: pd.DataFrame) -> None:
    IMAGES.mkdir(exist_ok=True)
    plt.rcParams.update({"figure.dpi": 150, "axes.titlesize": 12})

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(df["price_gbp"], bins=20, color=COLORS[0], edgecolor="white")
    ax.set_xlabel("Price (£)"); ax.set_ylabel("Books")
    ax.set_title("Book price distribution")
    fig.tight_layout(); fig.savefig(IMAGES / "price_distribution.png"); plt.close(fig)

    avg_by_rating = df.groupby("rating_stars")["price_gbp"].mean()
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar([f"{int(i)} stars" for i in avg_by_rating.index],
           avg_by_rating.values, color=COLORS[1])
    ax.set_ylabel("Average price (£)")
    ax.set_title("Average price by star rating")
    fig.tight_layout(); fig.savefig(IMAGES / "avg_price_by_rating.png"); plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=int, default=5,
                        help="Catalogue pages to scrape (20 books each)")
    parser.add_argument("--delay", type=float, default=1.0,
                        help="Seconds to wait between requests")
    args = parser.parse_args()

    raw = scrape(args.pages, args.delay)
    cleaned, cleaning = clean_and_validate(raw)
    findings = summarise(cleaned)
    make_charts(cleaned)

    OUTPUTS.mkdir(exist_ok=True)
    cleaned.to_csv(OUTPUTS / "books.csv", index=False)
    cleaned.to_excel(OUTPUTS / "books.xlsx", index=False, sheet_name="Books")
    summary = {"cleaning": cleaning, "findings": findings}
    (OUTPUTS / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
