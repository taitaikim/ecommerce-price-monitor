# Automated E-commerce Price & Inventory Monitor

A Python scraper that tracks product listings and syncs results to a live Google Sheet — built as a reusable price-monitoring pattern, not a one-off script.

## What it does

- Scrapes a full product catalogue (auto-detects the last page, no hardcoded limit)
- Compares every run against the previous snapshot and flags each item as `NEW`, price `UP`, price `DOWN`, or unchanged
- Highlights best-deal items (cheapest tier) and top-rated items directly in the sheet
- Writes a summary banner (timestamp + run stats) at the top of the sheet
- Appends every run to a `Run Log` tab, so the sheet doubles as a lightweight monitoring history

## Tech stack

- **Python** — `requests` + `BeautifulSoup` for scraping
- **Google Sheets API** via `gspread` + a service-account credential
- No database required — the Sheet itself is the datastore

## How it works

1. `scrape_books()` walks the target catalogue page by page until it hits a 404, collecting title / price / availability / rating for every item.
2. `get_previous_snapshot()` reads whatever is currently in the sheet (handles both the plain first-run format and the enriched format from later runs) to build a `{title: price}` map.
3. `build_rows()` diffs the new scrape against that snapshot and tags each row with a change label, plus flags for "best deal" / "top rated" formatting.
4. `update_google_sheet()` clears and rewrites the sheet, applies background-color formatting per row via `batch_format`, and appends a row to the `Run Log` tab.

## Setup

```bash
pip install -r requirements.txt
```

Create a Google Cloud service account, enable the Sheets API, download the JSON key as `credentials.json` (not included in this repo — see `.gitignore`), and share your target spreadsheet with the service account's `client_email` as an Editor.

```bash
python scraper_demo.py
```

## Notes

This demo targets [books.toscrape.com](http://books.toscrape.com), a public sandbox site built for scraping practice, so it's safe to run without any ToS concerns. The same pattern (page-walk → diff against previous state → highlight → log) drops into most e-commerce or listings sites with a swap of the CSS selectors in `scrape_books()`.

Available for freelance work on Upwork — custom scrapers, scheduled monitoring pipelines, and Google Sheets / API integrations.
