# Python Web Scraping & Data Collection

> Independent portfolio project by **Adnan Younas** — Python Data Analyst.
> This is a self-directed practice project, not paid client work.

## Business problem

Businesses often need structured data that only exists as web pages —
product catalogues, prices, listings. This project demonstrates a
complete, responsible scraping pipeline: collect the pages politely,
parse them into records, validate and deduplicate, then deliver clean
CSV + Excel files ready for analysis.

## Target site & responsible scraping

- Target: [books.toscrape.com](https://books.toscrape.com) — a demo
  bookstore **created specifically for scraping practice**, with
  fictional catalogue data. It publishes no robots.txt restrictions
  (the file returns 404); the scraper still checks robots.txt first
  and aborts if scraping is disallowed.
- Practices used: clear identifying User-Agent, 1-second delay between
  requests (configurable), polite retries with backoff, only public
  catalogue fields, no login and no personal data.

## What the script does (`scraper.py`)

1. Checks robots.txt, then scrapes catalogue pages (default 5 pages =
   100 books; `--pages` and `--delay` are configurable).
2. Parses each book's title, price (£), star rating, availability and
   product URL with BeautifulSoup.
3. Validates every record (title present, price > 0, rating 1–5) and
   removes duplicates on title + URL, logging both counts.
4. Exports `outputs/books.csv`, `outputs/books.xlsx`,
   `outputs/summary.json` and two charts.

## Results (from the actual run, 5 pages)

- **100 books** collected; 0 invalid and 0 duplicate records found.
- Prices range from **£10.16 to £58.11**, mean **£34.56**, median £34.78.
- Average rating **2.93 stars**; all 100 books were in stock.
- Most expensive book: *The Death of Humanity: and the Case for Life*
  at £58.11.
- Higher-rated books were not more expensive in this sample: 5-star
  books averaged £30.01 vs £35.52 for 1-star books.

## Screenshots (actual outputs)

![Price distribution](images/price_distribution.png)
![Average price by rating](images/avg_price_by_rating.png)

## How to run

```bash
pip install -r requirements.txt
python scraper.py                 # 5 pages, 1s delay (defaults)
python scraper.py --pages 10 --delay 1.5
```

## Tools

Python · Requests · BeautifulSoup · Pandas · Matplotlib · OpenPyXL
