"""SAMPLE PROJECT: combine three messy order files into one clean spreadsheet.

All names and orders are made up.
Run:   python clean_orders.py
Needs: pip install pandas openpyxl
"""
import re
from pathlib import Path

import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).parent
OUT = HERE / "clean_orders.xlsx"
COLUMNS = ["Order ID", "Date", "Customer", "Product", "Quantity", "Total"]

# Each file has its own layout, so each one gets its own clear settings.
FILES = [
    {"file": "online_shop.csv", "sep": ",", "date": "%m/%d/%Y", "decimal": ".",
     "columns": ["Order ID", "Order Date", "Customer", "Product", "Qty", "Total"]},
    {"file": "market_stall.csv", "sep": ";", "date": "%d.%m.%Y", "decimal": ",",
     "columns": ["ref", "date", "client name", "article", "quantity", "amount"]},
    {"file": "phone_orders.xlsx", "skip": 2, "date": None, "decimal": ".",
     "columns": ["Order no.", "Date", "Name", "Item", "How many", "Paid"]},
]


def clean_text(value):
    if pd.isna(value) or not str(value).strip():
        return None
    return " ".join(str(value).split()).title().replace("Usb", "USB")


def clean_money(value, decimal):
    if isinstance(value, (int, float)):
        return value
    text = re.sub(r"[^\d,.\-]", "", str(value))
    text = text.replace(".", "").replace(",", ".") if decimal == "," else text.replace(",", "")
    return pd.to_numeric(text, errors="coerce")


def read_file(settings):
    path = HERE / "input" / settings["file"]
    if path.suffix == ".csv":
        raw = pd.read_csv(path, sep=settings["sep"], dtype=str)
    else:
        raw = pd.read_excel(path, skiprows=settings["skip"])
    raw = raw.dropna(how="all")[settings["columns"]]
    raw.columns = COLUMNS
    data = pd.DataFrame({
        "Order ID": raw["Order ID"].str.upper().str.replace(" ", "-"),
        "Date": pd.to_datetime(raw["Date"], format=settings["date"], errors="coerce"),
        "Customer": raw["Customer"].map(clean_text),
        "Product": raw["Product"].map(clean_text),
        "Quantity": pd.to_numeric(raw["Quantity"], errors="coerce"),
        "Total": raw["Total"].map(lambda value: clean_money(value, settings["decimal"])),
    })
    data.loc[data["Quantity"] % 1 != 0, "Quantity"] = None  # 1.5 chairs is a mistake, not 1 chair
    data["Source file"] = settings["file"]
    return data


def style(writer):
    for sheet in writer.book.worksheets:
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="1F4E78")
        for number, column in enumerate(sheet.columns, 1):
            sheet.column_dimensions[get_column_letter(number)].width = 34 if column[0].value in ("Problem", "Step") else 19
            for cell in column[1:]:
                if column[0].value == "Date":
                    cell.number_format = "yyyy-mm-dd"
                if column[0].value == "Total":
                    cell.number_format = "#,##0.00"
        sheet.freeze_panes = "A2"


def main():
    everything = pd.concat([read_file(item) for item in FILES], ignore_index=True)

    # Rows with something missing are listed for a person to check, never guessed.
    missing = everything[COLUMNS].isna().any(axis=1)
    problems = everything[missing].copy()
    problems["Problem"] = problems.apply(
        lambda row: "Missing or invalid: " + ", ".join(c for c in COLUMNS if pd.isna(row[c])), axis=1)

    good = everything[~missing]
    repeated = good.duplicated(COLUMNS)
    good = good[~repeated]

    # The same order number with different details is also sent for checking.
    conflict = good.duplicated("Order ID", keep=False)
    conflicts = good[conflict].assign(Problem="Same order number, different details")
    clean = good[~conflict].sort_values(["Date", "Order ID"]).astype({"Quantity": int})
    check = pd.concat([problems, conflicts])

    log = pd.DataFrame([
        ["Rows read from 3 files", len(everything)],
        ["Exact repeats removed", int(repeated.sum())],
        ["Rows that need checking", len(check)],
        ["Clean orders", len(clean)],
    ], columns=["Step", "Rows"])
    assert len(everything) == repeated.sum() + len(check) + len(clean)

    with pd.ExcelWriter(OUT, engine="openpyxl") as writer:
        clean.to_excel(writer, sheet_name="Clean orders", index=False)
        check.to_excel(writer, sheet_name="Needs checking", index=False)
        log.to_excel(writer, sheet_name="What changed", index=False)
        style(writer)
    print(log.to_string(index=False))


if __name__ == "__main__":
    main()
