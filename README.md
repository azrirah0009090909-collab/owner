# Books Catalog Scraper (`books.toscrape.com`)

A modular Python web scraper built with **Playwright** to collect all 1,000 books across 50 catalog pages from [Books to Scrape](http://books.toscrape.com/), including detail-page attributes, data cleaning, error handling, and timestamping into a structured UTF-8 CSV file (`books_full.csv`).

## Key Features

- **Full Pagination (50 Pages):** Loops through all catalog pages (`1` to `50`) and resolves relative book URLs into full links.
- **Detail-Page Scraping:** Visits each individual book page to extract `Category`, `UPC`, and exact `Stock_Qty`.
- **Data Cleaning & Normalization:**
  - Converts `Price` to `float` and separates `Currency` (`GBP`).
  - Maps text star ratings (`One`–`Five`) into integers (`1`–`5`).
  - Extracts available stock counts as integers (`Stock_Qty`).
  - Adds `Scraped_At` (`YYYY-MM-DD HH:MM:SS`) for every scraped row.
- **Error Resilience:** Uses page timeouts and `try / except` blocks around page loads and item extraction so a single failed page or item does not stop the full run.

## Output Schema (`books_full.csv`)

| Column | Type | Description |
| :--- | :--- | :--- |
| `Page` | `int` | Catalog page number (`1`–`50`) |
| `Title` | `str` | Book title |
| `Price` | `float` | Numeric book price |
| `Currency` | `str` | Currency code (`GBP`) |
| `Rating` | `int` | Numeric star rating (`1`–`5`) |
| `Availability` | `str` | Raw availability text from catalog card |
| `Stock_Qty` | `int` | Exact available unit count from detail page |
| `Category` | `str` | Book category from breadcrumb trail |
| `UPC` | `str` | Universal Product Code from product details table |
| `URL` | `str` | Full URL to the book detail page |
| `Scraped_At` | `str` | Timestamp when the record was scraped |

## Setup & Execution

1. Install Playwright and download Chromium:

```powershell
pip install playwright
playwright install chromium