"""SAMPLE PROJECT: read PDF invoices with different layouts into one Excel file.

All invoices are made up. Works on PDFs that contain real text, not scanned photos.
Run:   python read_invoices.py
Needs: pip install pypdf openpyxl
"""
import re
from datetime import datetime
from pathlib import Path

from pypdf import PdfReader
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).parent
OUT = HERE / "invoices.xlsx"
NUMBER = r"(?:Invoice number:|Invoice No\.|INV #)\s*(\S+)"
DATE = r"(?:Invoice date:|Date:|Issued:)\s*(.+)"
TOTAL = r"(?:Total due:|Amount payable:|TOTAL:)\s*([\d,.]+)"
LINE = r"^(.+?) \| (\d+) x ([\d.]+) \| ([\d.]+)$"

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


def find(pattern, text, file):
    match = re.search(pattern, text, re.M)
    if not match:
        raise ValueError(f"{file.name}: could not find {pattern}")
    return match.group(1).strip()


def money(text):
    return float(text.replace(",", ""))


def read_date(text):
    for style in ("%Y-%m-%d", "%d/%m/%Y", "%d %B %Y"):
        try:
            return datetime.strptime(text, style).date()
        except ValueError:
            pass
    raise ValueError("Unknown date: " + text)


invoices, lines = [], []
for file in sorted((HERE / "invoices").glob("*.pdf")):
    text = "\n".join(page.extract_text() for page in PdfReader(file).pages)
    number = find(NUMBER, text, file)
    items = re.findall(LINE, text, re.M)
    net, tax, total = money(find(r"Net:\s*([\d,.]+)", text, file)), money(find(r"Tax 20%:\s*([\d,.]+)", text, file)), money(find(TOTAL, text, file))
    adds_up = abs(net + tax - total) < 0.01 and abs(sum(float(i[3]) for i in items) - net) < 0.01
    invoices.append([number, text.splitlines()[0].strip(), read_date(find(DATE, text, file)), net, tax, total, "OK" if adds_up else "Check total", file.name])
    lines += [[number, name, int(quantity), float(price), float(amount)] for name, quantity, price, amount in items]

book = Workbook()
book.remove(book.active)
sheet = write_sheet(book, "Invoices", ["Invoice", "Supplier", "Date", "Net", "Tax", "Total", "Check", "File"], invoices, [12, 28, 13, 12, 12, 12, 14, 18])
for cell in sheet["G"][1:]:
    if cell.value != "OK":
        cell.fill = PatternFill("solid", fgColor="F8CBAD")
write_sheet(book, "Invoice lines", ["Invoice", "Item", "Quantity", "Price", "Amount"], lines, [12, 22, 11, 11, 12])
book.save(OUT)
print(f"Read {len(invoices)} invoices and {len(lines)} lines. To check: {sum(i[6] != 'OK' for i in invoices)}")
