import csv
from datetime import datetime
import re
from urllib.parse import urljoin

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright


BASE_URL = "http://books.toscrape.com/"
START_PAGE = 1
END_PAGE = 50
OUTPUT_FILE = "books_full.csv"
TIMEOUT_MS = 15000

RATING_MAP = {
	"One": 1,
	"Two": 2,
	"Three": 3,
	"Four": 4,
	"Five": 5,
}


def parse_price(raw_price: str):
	currency = "GBP" if "£" in raw_price else ""
	cleaned_str = raw_price.replace("£", "").replace(",", "").strip()
	price = float(cleaned_str) if cleaned_str else ""
	return price, currency


def parse_stock_qty(availability_text: str):
	match = re.search(r"\((\d+)\s+available\)", availability_text)
	return int(match.group(1)) if match else ""


def extract_book_details(detail_page, product_url: str):
	detail_page.goto(product_url, wait_until="domcontentloaded")

	category = ""
	upc = ""
	stock_qty = ""

	breadcrumb_links = detail_page.locator(".breadcrumb li a")
	if breadcrumb_links.count() >= 3:
		category = breadcrumb_links.nth(2).inner_text().strip()

	rows = detail_page.locator("table.table-striped tr")
	for r in range(rows.count()):
		row = rows.nth(r)
		header = row.locator("th").inner_text().strip()
		value = row.locator("td").inner_text().strip()
		if header == "UPC":
			upc = value
		elif header == "Availability":
			stock_qty = parse_stock_qty(value)

	return category, upc, stock_qty


def main():
	saved_count = 0

	with sync_playwright() as p:
		browser = p.chromium.launch(headless=True)
		page = browser.new_page()
		page.set_default_timeout(TIMEOUT_MS)
		detail_page = browser.new_page()
		detail_page.set_default_timeout(TIMEOUT_MS)

		with open(OUTPUT_FILE, mode="w", newline="", encoding="utf-8-sig") as file:
			writer = csv.writer(file)
			writer.writerow([
				"Page", "Title", "Price", "Currency", "Rating",
				"Availability", "Stock_Qty", "Category", "UPC", "URL",
				"Scraped_At",
			])

			for page_num in range(START_PAGE, END_PAGE + 1):
				url = (
					BASE_URL
					if page_num == 1
					else f"{BASE_URL}catalogue/page-{page_num}.html"
				)
				try:
					page.goto(url, wait_until="domcontentloaded")
				except PlaywrightTimeoutError:
					print(f"[Warning] Timeout on Page {page_num}, skipping...")
					continue
				except Exception as e:
					print(f"[Error] Failed to load Page {page_num}: {e}")
					continue

				books = page.locator(".product_pod")
				for i in range(books.count()):
					try:
						book = books.nth(i)
						link_el = book.locator("h3 a")
						title = link_el.get_attribute("title") or ""
						href = link_el.get_attribute("href") or ""
						product_url = urljoin(url, href)

						raw_price = book.locator(".price_color").inner_text().strip()
						price, currency = parse_price(raw_price)
						rating_class = book.locator(".star-rating").get_attribute("class") or ""
						rating_word = rating_class.replace("star-rating", "").strip()
						rating = RATING_MAP.get(rating_word, rating_word)
						availability = book.locator(".instock.availability").inner_text().strip()

						category, upc, stock_qty = extract_book_details(detail_page, product_url)
						scraped_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
						writer.writerow([
							page_num, title, price, currency, rating, availability,
							stock_qty, category, upc, product_url, scraped_at,
						])
						saved_count += 1
					except Exception as e:
						print(f"[Warning] Skipped item {i + 1} on Page {page_num}: {e}")

				print(f"Finished Page {page_num}/{END_PAGE}")

		browser.close()

	print(f"Done! Total saved books: {saved_count}")


if __name__ == "__main__":
	main()
