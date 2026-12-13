import csv
import re
from urllib.parse import urljoin
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

rating_map = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}

saved_count = 0

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.set_default_timeout(15000)

    detail_page = browser.new_page()
    detail_page.set_default_timeout(15000)

    with open("books_full.csv", mode="w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow([
            "Page",
            "Title",
            "Price",
            "Currency",
            "Rating",
            "Availability",
            "Stock_Qty",
            "Category",
            "UPC",
            "URL",
        ])

        for page_num in range(1, 51):
            if page_num == 1:
                url = "http://books.toscrape.com/"
            else:
                url = f"http://books.toscrape.com/catalogue/page-{page_num}.html"

            try:
                page.goto(url, wait_until="domcontentloaded")
            except PlaywrightTimeoutError:
                print(f"[Warning] Timeout on Page {page_num}, skipping...")
                continue
            except Exception as e:
                print(f"[Error] Failed to load Page {page_num}: {e}")
                continue

            books = page.locator(".product_pod")
            count = books.count()

            for i in range(count):
                try:
                    book = books.nth(i)
                    link_el = book.locator("h3 a")
                    title = link_el.get_attribute("title") or ""
                    href = link_el.get_attribute("href") or ""
                    product_url = urljoin(url, href)

                    raw_price = book.locator(".price_color").inner_text().strip()
                    currency = "GBP" if "£" in raw_price else ""
                    cleaned_price_str = raw_price.replace("£", "").replace(",", "").strip()
                    price = float(cleaned_price_str) if cleaned_price_str else ""

                    rating_class = book.locator(".star-rating").get_attribute("class") or ""
                    rating_word = rating_class.replace("star-rating", "").strip()
                    rating = rating_map.get(rating_word, rating_word)

                    availability = book.locator(".instock.availability").inner_text().strip()

                    # الدخول لصفحة الكتاب لسحب التفاصيل الداخلية
                    category = ""
                    upc = ""
                    stock_qty = ""

                    detail_page.goto(product_url, wait_until="domcontentloaded")

                    breadcrumb_links = detail_page.locator(".breadcrumb li a")
                    if breadcrumb_links.count() >= 3:
                        category = breadcrumb_links.nth(2).inner_text().strip()

                    rows = detail_page.locator("table.table-striped tr")
                    for r in range(rows.count()):
                        header = rows.nth(r).locator("th").inner_text().strip()
                        value = rows.nth(r).locator("td").inner_text().strip()
                        if header == "UPC":
                            upc = value
                        elif header == "Availability":
                            match = re.search(r"\((\d+)\s+available\)", value)
                            stock_qty = int(match.group(1)) if match else ""

                    writer.writerow([
                        page_num,
                        title,
                        price,
                        currency,
                        rating,
                        availability,
                        stock_qty,
                        category,
                        upc,
                        product_url,
                    ])
                    saved_count += 1
                except Exception as e:
                    print(f"[Warning] Skipped item {i + 1} on Page {page_num}: {e}")
                    continue

            print(f"Finished Page {page_num}/50")

    browser.close()

print(f"Done! Total saved books: {saved_count}")