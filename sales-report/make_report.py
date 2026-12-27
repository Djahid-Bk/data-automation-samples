"""SAMPLE PROJECT: turn monthly sales files into one Excel report with charts.

All sales are made up. Put a new monthly CSV in "sales files" and run this again:
the report is rebuilt with the new month included.
Run:   python make_report.py
Needs: pip install pandas openpyxl
"""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, PatternFill

HERE = Path(__file__).parent
OUT = HERE / "sales_report.xlsx"
NEEDED = ["Date", "Product", "Region", "Units", "Price"]
HEAD = PatternFill("solid", fgColor="1F4E78")


def load():
    files = sorted((HERE / "sales files").glob("*.csv"))
    if not files:
        raise SystemExit("No CSV files found in 'sales files'.")
    parts = []
    for path in files:
        part = pd.read_csv(path)
        absent = [name for name in NEEDED if name not in part.columns]
        if absent or part[NEEDED].isna().any().any():
            raise SystemExit(f"{path.name} has missing columns or empty cells. Nothing was changed.")
        parts.append(part[NEEDED])
    data = pd.concat(parts, ignore_index=True)
    data["Date"] = pd.to_datetime(data["Date"], format="%Y-%m-%d")
    data["Month"] = data["Date"].dt.strftime("%Y-%m")
    return data.sort_values("Date"), len(files)


def table(sheet, row, title, labels, column):
    """Write a small table whose totals are live Excel formulas."""
    for number, text in enumerate([title, "Revenue"], 1):
        cell = sheet.cell(row, number, text)
        cell.font, cell.fill = Font(bold=True, color="FFFFFF"), HEAD
    for offset, label in enumerate(labels, 1):
        sheet.cell(row + offset, 1, label)
        cell = sheet.cell(row + offset, 2, f"=SUMIFS(Data!G:G,Data!{column}:{column},A{row + offset})")
        cell.number_format = "#,##0.00"
    return row + len(labels)


def chart(sheet, title, first, last, place):
    graph = BarChart()
    graph.title, graph.legend, graph.height, graph.width = title, None, 7, 14
    graph.add_data(Reference(sheet, min_col=2, min_row=first, max_row=last), titles_from_data=True)
    graph.set_categories(Reference(sheet, min_col=1, min_row=first + 1, max_row=last))
    graph.x_axis.delete = graph.y_axis.delete = False
    graph.y_axis.numFmt = "#,##0"
    sheet.add_chart(graph, place)


def main():
    data, count = load()
    book = Workbook()
    report, sheet = book.active, book.create_sheet("Data")
    report.title = "Report"

    sheet.append(["Date", "Month", "Product", "Region", "Units", "Price", "Revenue"])
    for number, row in enumerate(data.itertuples(), 2):
        sheet.append([row.Date.to_pydatetime(), row.Month, row.Product, row.Region, row.Units, row.Price, f"=E{number}*F{number}"])
        sheet.cell(number, 1).number_format = "yyyy-mm-dd"
    for cell in sheet[1]:
        cell.font, cell.fill = Font(bold=True, color="FFFFFF"), HEAD
    sheet.freeze_panes = "A2"
    for letter in "ABCDEFG":
        sheet.column_dimensions[letter].width = 15

    report["A1"] = "Sales report (sample data)"
    report["A1"].font = Font(bold=True, size=16)
    report["A2"], report["B2"] = "Total revenue", "=SUM(Data!G:G)"
    report["A3"], report["B3"] = "Units sold", "=SUM(Data!E:E)"
    report["B2"].number_format = "#,##0.00"
    report.column_dimensions["A"].width, report.column_dimensions["B"].width = 20, 16

    row = 5
    for title, column, name, place in [("Month", "B", "Month", "D2"), ("Product", "C", "Product", "D17"),
                                       ("Region", "D", "Region", "D32")]:
        last = table(report, row, title, sorted(data[name].unique()), column)
        chart(report, f"Revenue by {title.lower()}", row, last, place)
        row = last + 2
    book.save(OUT)
    revenue = (data["Units"] * data["Price"]).sum()
    print(f"{count} files, {len(data)} sales, revenue {revenue:,.2f}. Saved {OUT.name}")


if __name__ == "__main__":
    main()
