"""SAMPLE PROJECT: compare two price lists and show what changed.

All products and prices are made up.
Run:   python compare_prices.py
Needs: pip install openpyxl
"""
import csv
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).parent
OUT = HERE / "price_changes.xlsx"
COLOURS = {"Cheaper": "C6E0B4", "More expensive": "F8CBAD", "New": "BDD7EE", "Removed": "D9D9D9", "Please check": "FFE699"}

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


def price(text):
    """Read 1250.00 and 1,250.00. Anything unclear stays as text, so a person can check it."""
    text = (text or "").strip()
    return float(text.replace(",", "")) if re.fullmatch(r"\d+(\.\d+)?|\d{1,3}(,\d{3})+\.\d{2}", text) else text or "No price"


def load(name):
    with open(HERE / "input" / name, newline="", encoding="utf-8") as file:
        return {row["SKU"]: (row["Product"], price(row["Price"])) for row in csv.DictReader(file)}


old, new = load("prices_monday.csv"), load("prices_friday.csv")
changes = []
for sku in sorted(old.keys() | new.keys()):
    name = (new.get(sku) or old.get(sku))[0]
    before, after = old.get(sku, (None, None))[1], new.get(sku, (None, None))[1]
    if isinstance(before, str) or isinstance(after, str):
        changes.append([sku, name, before, after, None, None, "Please check"])
        continue
    if before == after:
        continue
    if before is None or after is None:
        changes.append([sku, name, before, after, None, None, "New" if before is None else "Removed"])
    else:
        changes.append([sku, name, before, after, round(after - before, 2), after / before - 1 if before else None, "Cheaper" if after < before else "More expensive"])

order = list(COLOURS)
changes.sort(key=lambda row: (order.index(row[6]), row[5] or 0))
book = Workbook()
book.remove(book.active)
sheet = write_sheet(book, "Price changes", ["SKU", "Product", "Monday", "Friday", "Change", "Change %", "Result"], changes, [11, 26, 11, 11, 11, 12, 17])
for row in sheet.iter_rows(min_row=2):
    row[5].number_format = "0.0%"
    row[6].fill = PatternFill("solid", fgColor=COLOURS[row[6].value])
book.save(OUT)
print(f"Compared {len(old.keys() | new.keys())} products, {len(changes)} changed")
