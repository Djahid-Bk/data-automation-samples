"""Split one big order file into one Excel file per region, plus a summary.
Change SPLIT_BY to split by another column."""
import re
from pathlib import Path

import pandas as pd

SPLIT_BY = "Region"
HERE = Path(__file__).parent
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)

orders = pd.read_csv(HERE / "all_orders.csv", parse_dates=["Date"])
orders["Date"] = orders["Date"].dt.date
orders[SPLIT_BY] = orders[SPLIT_BY].astype("string").str.strip().fillna(f"No {SPLIT_BY.lower()}").astype(str)

def save(table, path):
    with pd.ExcelWriter(path, engine="openpyxl") as book:
        table.to_excel(book, index=False)
        sheet = next(iter(book.sheets.values()))
        sheet.freeze_panes = "A2"
        for column in sheet.columns:
            sheet.column_dimensions[column[0].column_letter].width = 16

used = {"summary"}

def file_name(name):
    """Make a name every computer accepts. Windows sees "North" and "north" as one file, so the second gets a number."""
    base = free = re.sub(r'[<>:"/\\|?*]', "-", name).strip(" .")
    number = 2
    while free.lower() in used:
        free, number = f"{base} ({number})", number + 1
    used.add(free.lower())
    return free + ".xlsx"

for name, part in orders.groupby(SPLIT_BY):
    save(part, OUT / file_name(name))

summary = orders.groupby(SPLIT_BY).agg(Orders=("Order", "count"), Items=("Quantity", "sum"), Total=("Total", "sum")).round(2).reset_index()
save(summary, OUT / "Summary.xlsx")
if summary["Orders"].sum() != len(orders):
    raise SystemExit("Some orders are missing from the files")
print(f"{len(orders)} orders split into {len(summary)} files")
