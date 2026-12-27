"""SAMPLE PROJECT: a stock tracker in Excel that updates itself with formulas.

All items are made up. Add a line to the Movements sheet and the stock updates in Excel.
Run:   python build_tracker.py
Needs: pip install openpyxl
"""
import csv
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).parent
OUT = HERE / "stock_tracker.xlsx"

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


def load(name):
    with open(HERE / "input" / name, newline="", encoding="utf-8") as file:
        return list(csv.reader(file))[1:]


products, movements = load("products.csv"), load("movements.csv")
rows = []
for n, (item_id, name, opening, reorder, cost) in enumerate(products, 2):
    rows.append([item_id, name, int(opening),
                 f'=SUMIFS(Movements!$D$2:$D$2000,Movements!$B$2:$B$2000,A{n},Movements!$C$2:$C$2000,"In")',
                 f'=SUMIFS(Movements!$D$2:$D$2000,Movements!$B$2:$B$2000,A{n},Movements!$C$2:$C$2000,"Out")',
                 f"=C{n}+D{n}-E{n}", int(reorder), f'=IF(F{n}<=G{n},"Order now","OK")', float(cost), f"=F{n}*I{n}"])
book = Workbook()
book.remove(book.active)
stock = write_sheet(book, "Stock", ["Item ID", "Item", "Opening", "In", "Out", "Stock now", "Reorder at", "Status", "Unit cost", "Stock value"], rows, [10, 18, 11, 9, 9, 12, 12, 13, 11, 13])
last = len(rows) + 1
stock.conditional_formatting.add(f"H2:H{last}", FormulaRule(formula=['$H2="Order now"'], fill=PatternFill("solid", bgColor="F8CBAD")))
stock[f"I{last + 2}"] = "Total value"
stock[f"J{last + 2}"] = f"=SUM(J2:J{last})"
stock[f"I{last + 2}"].font = stock[f"J{last + 2}"].font = Font(bold=True)
moves = write_sheet(book, "Movements", ["Date", "Item ID", "In or out", "Quantity"], [[date.fromisoformat(d), i, k, int(q)] for d, i, k, q in movements], [13, 11, 12, 11])
for formula, cells in ((f"=Stock!$A$2:$A${last}", "B2:B2000"), ('"In,Out"', "C2:C2000")):
    rule = DataValidation(type="list", formula1=formula)
    moves.add_data_validation(rule)
    rule.add(cells)
book.save(OUT)
print(f"Tracker built with {len(rows)} items and {len(movements)} movements")
