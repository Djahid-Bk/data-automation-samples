"""SAMPLE PROJECT: collect every product from a practice website into Excel.

Website: https://books.toscrape.com (made for practising web scraping).
Run:     python collect_prices.py
Needs:   pip install requests beautifulsoup4 openpyxl
"""
import re
import time
from collections import defaultdict
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

START = "https://books.toscrape.com/"
OUT = Path(__file__).with_name("book_prices.xlsx")
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
session = requests.Session()


def get_page(url):
    """Download one page. Try three times, and stop with an error if it still fails."""
    for attempt in range(3):
        try:
            reply = session.get(url, timeout=20)
            reply.raise_for_status()
            time.sleep(0.1)  # be polite to the website
            return BeautifulSoup(reply.content, "html.parser")
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2)


def collect():
    home = get_page(START)
    site_total = int(home.select_one("form.form-horizontal strong").text)
    rows = []
    for link in home.select("div.side_categories ul li ul li a"):
        category, url = link.text.strip(), urljoin(START, link["href"])
        while url:
            page = get_page(url)
            for item in page.select("article.product_pod"):
                title = item.select_one("h3 a")
                rows.append({
                    "Title": title["title"],
                    "Category": category,
                    "Price (GBP)": float(re.search(r"[\d.]+", item.select_one(".price_color").text).group()),
                    "Rating (1-5)": RATINGS[item.select_one("p.star-rating")["class"][1]],
                    "In stock": "Yes" if "In stock" in item.select_one(".availability").text else "No",
                    "Link": urljoin(url, title["href"]),
                })
            following = page.select_one("li.next a")
            url = urljoin(url, following["href"]) if following else None
    return rows, site_total


def style(sheet, widths):
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
    for number, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(number)].width = width
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions


def save(rows):
    book = Workbook()
    products = book.active
    products.title = "Products"
    products.append(list(rows[0]))
    for row in rows:
        products.append(list(row.values()))
    for row in products.iter_rows(min_row=2):
        row[0].data_type = "s"  # keep titles as plain text
        row[2].number_format = "£0.00"
        row[5].hyperlink = row[5].value
    style(products, [60, 22, 13, 13, 10, 60])

    groups = defaultdict(list)
    for row in rows:
        groups[row["Category"]].append(row["Price (GBP)"])
    summary = book.create_sheet("By category")
    summary.append(["Category", "Products", "Average price", "Lowest", "Highest"])
    for name, prices in sorted(groups.items()):
        summary.append([name, len(prices), round(sum(prices) / len(prices), 2), min(prices), max(prices)])
    for row in summary.iter_rows(min_row=2, min_col=3):
        for cell in row:
            cell.number_format = "£0.00"
    style(summary, [24, 12, 15, 12, 12])
    book.save(OUT)


if __name__ == "__main__":
    rows, site_total = collect()
    unique = len({row["Link"] for row in rows})
    print(f"Website says {site_total} products. Collected {len(rows)}, unique {unique}.")
    if not len(rows) == unique == site_total:
        raise SystemExit("Counts do not match, so no file was saved.")
    save(rows)
    print("Saved", OUT.name)
