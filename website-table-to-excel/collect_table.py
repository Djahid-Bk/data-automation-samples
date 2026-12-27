"""SAMPLE PROJECT: collect a long table spread over many web pages into Excel.

Website: https://www.scrapethissite.com (made for practising web scraping).
Run:     python collect_table.py
Needs:   pip install requests beautifulsoup4 openpyxl
"""
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

URL = "https://www.scrapethissite.com/pages/forms/"
OUT = Path(__file__).with_name("team_stats.xlsx")
FIELDS = ["name", "year", "wins", "losses", "ot-losses", "pct", "gf", "ga", "diff"]
HEADER = ["Team", "Year", "Wins", "Losses", "Overtime losses", "Win rate", "Goals for", "Goals against", "Goal difference"]

def write_sheet(book, name, header, rows, widths):
    """Write one tidy sheet: coloured header, frozen top row, filters."""
    sheet = book.create_sheet(name)
    sheet.append(header)
    for row in rows:
        sheet.append(row)
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
    for number, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(number)].width = width
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    return sheet


def number(text):
    """Turn text into a number, and keep empty cells empty."""
    if not text:
        return None
    return float(text) if "." in text else int(text)


def collect():
    rows, page = [], 1
    while True:
        reply = requests.get(URL, params={"page_num": page, "per_page": 100}, timeout=30)
        reply.raise_for_status()
        teams = BeautifulSoup(reply.content, "html.parser").select("tr.team")
        if not teams:
            return rows
        for team in teams:
            cells = [team.select_one("td." + field).get_text(strip=True) for field in FIELDS]
            rows.append([cells[0]] + [number(cell) for cell in cells[1:]])
        page += 1
        time.sleep(0.5)  # be polite to the website


if __name__ == "__main__":
    rows = collect()
    if not rows:
        raise SystemExit("Nothing was collected, so no file was saved.")
    book = Workbook()
    book.remove(book.active)
    sheet = write_sheet(book, "Team stats", HEADER, rows, [28, 9, 9, 9, 16, 11, 11, 14, 16])
    for cell in sheet["F"][1:]:
        cell.number_format = "0.0%"
    book.save(OUT)
    print(f"Saved {len(rows)} rows to {OUT.name}")
