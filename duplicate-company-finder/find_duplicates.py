"""SAMPLE PROJECT: find the same company written in different ways.

All companies are made up. Nothing is deleted: likely repeats are grouped for a person to approve.
Run:   python find_duplicates.py
Needs: pip install openpyxl
"""
import csv
import re
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).parent
OUT = HERE / "duplicates.xlsx"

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


def clean_name(text):
    """Lower case, no accents or punctuation, in any alphabet."""
    text = "".join(c for c in unicodedata.normalize("NFKD", text.casefold()) if not unicodedata.combining(c))
    text = re.sub(r"[^\w ]|_", "", text)
    return " ".join(re.sub(r"\b(ltd|limited|inc|llc|gmbh)\b", "", text).split())


def clean_site(text):
    return re.sub(r"^(https?://)?(www\.)?", "", text.lower()).strip("/")


def reason(a, b):
    """Say why two rows look like the same company, or return nothing."""
    if a["site"] and a["site"] == b["site"]:
        return "Same website"
    if a["name"] and b["name"] and a["City"] == b["City"]:
        if a["name"] == b["name"]:
            return "Same name and city"
        if SequenceMatcher(None, a["name"], b["name"]).ratio() >= 0.94:
            return "Very similar name, same city"
    return None


with open(HERE / "input/companies.csv", newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))
for row in rows:
    row["name"], row["site"], row["group"], row["why"] = clean_name(row["Company"]), clean_site(row["Website"]), None, set()

groups = []
for i, a in enumerate(rows):
    for b in rows[i + 1:]:
        why = reason(a, b)
        if not why:
            continue
        a["why"].add(why)
        b["why"].add(why)
        first, second = a["group"] or [a], b["group"] or [b]
        if first is second:
            continue
        merged = first + second
        groups = [g for g in groups if g is not first and g is not second] + [merged]
        for member in merged:
            member["group"] = merged

table = []
for number, group in enumerate(sorted(groups, key=lambda g: min(r["name"] for r in g)), 1):
    for row in sorted(group, key=lambda r: int(r["Row"])):
        table.append([number, int(row["Row"]), row["Company"], row["City"], row["Website"], ", ".join(sorted(row["why"]))])
single = [[int(r["Row"]), r["Company"], r["City"], r["Website"]] for r in rows if not r["group"]]
book = Workbook()
book.remove(book.active)
write_sheet(book, "Likely repeats", ["Group", "Row", "Company", "City", "Website", "Why"], table, [9, 8, 32, 12, 38, 44])
write_sheet(book, "No repeats found", ["Row", "Company", "City", "Website"], single, [8, 32, 12, 38])
book.save(OUT)
print(f"{len(rows)} rows, {len(groups)} groups of likely repeats, {len(rows) - len(table) + len(groups)} different companies")
