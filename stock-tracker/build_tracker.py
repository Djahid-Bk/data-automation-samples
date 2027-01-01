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
known = {row[0] for row in products}
unknown = sorted({row[1] for row in movements} - known)  # mistyped codes get their own line, so nothing is lost
products += [[code, "Not in the product list", 0, 0, 0] for code in unknown]
end = max(2000, len(movements) + 1000)  # last row the formulas read, with room for new lines
rows = []
for n, (item_id, name, opening, reorder, cost) in enumerate(products, 2):
    rows.append([item_id, name, int(opening),
                 f'=SUMIFS(Movements!$D$2:$D${end},Movements!$B$2:$B${end},A{n},Movements!$C$2:$C${end},"In")',
                 f'=SUMIFS(Movements!$D$2:$D${end},Movements!$B$2:$B${end},A{n},Movements!$C$2:$C${end},"Out")',
                 f"=C{n}+D{n}-E{n}", int(reorder), f'=IF(F{n}<=G{n},"Order now","OK")' if item_id in known else "Check the code", float(cost), f"=F{n}*I{n}"])
book = Workbook()
book.remove(book.active)
stock = write_sheet(book, "Stock", ["Item ID", "Item", "Opening", "In", "Out", "Stock now", "Reorder at", "Status", "Unit cost", "Stock value"], rows, [10, 18, 11, 9, 9, 12, 12, 13, 11, 13])
last = len(rows) + 1
stock.conditional_formatting.add(f"H2:H{last}", FormulaRule(formula=['$H2="Order now"'], fill=PatternFill("solid", bgColor="F8CBAD")))
stock[f"I{last + 2}"] = "Total value"
stock[f"J{last + 2}"] = f"=SUM(J2:J{last})"
stock[f"I{last + 2}"].font = stock[f"J{last + 2}"].font = Font(bold=True)
moves = write_sheet(book, "Movements", ["Date", "Item ID", "In or out", "Quantity"], [[date.fromisoformat(d), i, k, int(q)] for d, i, k, q in movements], [13, 11, 12, 11])
for formula, cells in ((f"=Stock!$A$2:$A${last}", f"B2:B{end}"), ('"In,Out"', f"C2:C{end}")):
    rule = DataValidation(type="list", formula1=formula)
    moves.add_data_validation(rule)
    rule.add(cells)
book.save(OUT)
print(f"Tracker built with {len(rows)} items and {len(movements)} movements")
if unknown:
    print("Not in the product list, please check:", ", ".join(unknown))
