"""SAMPLE PROJECT: match store orders with payments and list every problem.

All data is made up.
Run:   python match_payments.py
Needs: pip install pandas openpyxl
"""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).parent
OUT = HERE / "payment_check.xlsx"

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


orders = pd.read_csv(HERE / "input/orders.csv", dtype={"Order ID": str})
payments = pd.read_csv(HERE / "input/payments.csv", dtype={"Order ref": str})
payments["Order ref"] = payments["Order ref"].fillna("").str.strip().str.upper()
# A payment without an order number keeps its own row, so no money goes missing.
payments["Order ref"] = payments["Order ref"].mask(payments["Order ref"] == "", "No number: " + payments["Payment ID"].astype(str))
paid = payments.groupby("Order ref").agg(Paid=("Amount", "sum"), Fees=("Fee", "sum"), Payments=("Amount", "size"))
table = orders.merge(paid, how="outer", left_on="Order ID", right_index=True)
table["Payments"] = table["Payments"].fillna(0).astype(int)
table[["Paid", "Fees"]] = table[["Paid", "Fees"]].fillna(0)


def status(row):
    if pd.isna(row["Order total"]):
        return "Unknown order"
    if row["Payments"] == 0:
        return "Not paid"
    if abs(row["Paid"] - row["Order total"]) < 0.01:
        return "Matched" if row["Payments"] == 1 else "Paid in parts"
    if row["Payments"] > 1 and row["Paid"] > row["Order total"]:
        return "Paid twice"
    return "Wrong amount"


table["Status"] = table.apply(status, axis=1)
table["Difference"] = (table["Paid"] - table["Order total"].fillna(0)).round(2)
table = table[["Order ID", "Order date", "Order total", "Paid", "Difference", "Fees", "Payments", "Status"]].sort_values("Order ID")
rows = [[None if pd.isna(value) else value for value in row] for row in table.astype(object).values.tolist()]
problems = [row for row in rows if row[-1] not in ("Matched", "Paid in parts")]
counts = [[name, int(count)] for name, count in table["Status"].value_counts().items()]

book = Workbook()
book.remove(book.active)
widths = [12, 13, 13, 12, 13, 10, 11, 16]
write_sheet(book, "Summary", ["Status", "Orders"], counts, [18, 10])
write_sheet(book, "Problems", list(table.columns), problems, widths)
write_sheet(book, "All orders", list(table.columns), rows, widths)
book.save(OUT)
print(dict(counts))
