"""Builds a deadline dashboard workbook. Paste fresh rows into the two import sheets and everything updates.

Formulas use only functions that exist in both Excel and Google Sheets. No macros.
All names and tasks are made up."""
import datetime as dt
import random
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import DataBarRule, FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).parent
TODAY = dt.date(2027, 1, 15)
ROWS = 300  # rows the formulas cover
random.seed(7)

PROJECTS = ["School supplies", "Water pump", "Clinic visit", "Summer trip", "Newsletter"]
PEOPLE = [("P01", "Amina Reyes"), ("P02", "Tom Keller"), ("P03", "Grace Lindo"), ("P04", "Marc Oduya")]
STEPS = ["Agree the budget", "Collect quotes", "Book transport", "Confirm the date", "Send the update",
         "Check the forms", "Order materials", "Thank the donors", "Share the photos"]


def tasks():
    n = 0
    for project in PROJECTS:
        for step in random.sample(STEPS, random.randint(6, 9)):
            n += 1
            due = TODAY + dt.timedelta(days=random.randint(-24, 40))
            chance = 0.55 if due < TODAY else 0.2
            status = "Done" if random.random() < chance else random.choice(["Not started", "In progress"])
            yield [f"T{n:03d}", project, step, random.choice(PEOPLE)[0], due, status]


INK, BLUE, PALE, RED = "1E2A44", "2F5DA8", "E9EFF8", "C0392B"
fill = lambda c: PatternFill("solid", fgColor=c)


def header(ws, row, names, col=1):
    for i, name in enumerate(names):
        c = ws.cell(row, col + i, name)
        c.font, c.fill = Font(bold=True, color="FFFFFF"), fill(INK)
        c.alignment = Alignment(vertical="center", wrap_text=True)


def widths(ws, sizes):
    for i, w in enumerate(sizes, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def build(path):
    wb = Workbook()
    d = wb.active
    d.title = "Dashboard"
    t, p, w, x = (wb.create_sheet(n) for n in ("Import tasks", "Import people", "Working", "Export"))

    header(t, 1, ["Task ID", "Project", "Task", "Person ID", "Due date", "Status"])
    for row in tasks():
        t.append(row)
    for r in range(2, ROWS + 2):
        t.cell(r, 5).number_format = "dd mmm yyyy"
    dv = DataValidation(type="list", formula1='"Not started,In progress,Done"', allow_blank=True)
    t.add_data_validation(dv)
    dv.add(f"F2:F{ROWS+1}")
    widths(t, [10, 20, 24, 12, 14, 14])
    header(p, 1, ["Person ID", "Name"])
    for row in PEOPLE:
        p.append(row)
    widths(p, [12, 22])

    # Working: one formula row per task. "Late rank" puts the oldest overdue task first.
    header(w, 1, ["Is open", "Is overdue", "Due in 7 days", "Late rank", "Open rank", "Problem"])
    for r in range(2, ROWS + 2):
        T = f"'Import tasks'!"
        w[f"A{r}"] = f'=IF(AND({T}A{r}<>"",{T}F{r}<>"Done"),1,0)'
        w[f"B{r}"] = f'=IF(AND(A{r}=1,ISNUMBER({T}E{r}),{T}E{r}<Dashboard!$C$3),1,0)'
        w[f"C{r}"] = f'=IF(AND(A{r}=1,ISNUMBER({T}E{r}),{T}E{r}>=Dashboard!$C$3,{T}E{r}<=Dashboard!$C$3+7),1,0)'
        w[f"D{r}"] = f'=IF(B{r}=1,COUNTIFS($B$2:$B${ROWS+1},1,{T}$E$2:$E${ROWS+1},"<"&{T}E{r})+COUNTIFS($B$2:$B{r},1,{T}$E$2:$E{r},{T}E{r}),"")'
        w[f"E{r}"] = f'=IF(A{r}=1,SUM($A$2:$A{r}),"")'
        w[f"F{r}"] = (f'=IF({T}A{r}="","",IF(NOT(ISNUMBER({T}E{r})),"No valid due date",'
                      f'IF(COUNTIF(\'Import people\'!$A$2:$A$200,{T}D{r})=0,"Unknown person",'
                      f'IF(COUNTIF({T}$A$2:$A${ROWS+1},{T}A{r})>1,"Repeated task ID",""))))')
    widths(w, [10, 11, 14, 11, 11, 22])

    # Dashboard
    d.sheet_view.showGridLines = False
    widths(d, [3, 24, 16, 14, 14, 14, 16])
    d["B1"] = "Deadline dashboard"
    d["B1"].font = Font(size=22, bold=True, color=INK)
    d["B2"] = "Example data. Paste new rows into the two import sheets and this page updates."
    d["B2"].font = Font(color="5B6780")
    d["B3"], d["C3"] = "Check date", TODAY
    d["D3"] = "Type =TODAY() here to use the current date"
    d["D3"].font = Font(italic=True, color="5B6780")
    d["C3"].number_format, d["C3"].fill = "dd mmm yyyy", fill("FFF4CC")
    d["B3"].font = Font(bold=True)
    cards = [("Overdue", "=SUM(Working!B2:B%d)" % (ROWS + 1), RED), ("Due in 7 days", "=SUM(Working!C2:C%d)" % (ROWS + 1), "B7791F"),
             ("Still open", "=SUM(Working!A2:A%d)" % (ROWS + 1), BLUE),
             ("Done", f"=COUNTIFS('Import tasks'!F2:F{ROWS+1},\"Done\")", "2E7D4F"),
             ("Rows to fix", f'=SUMPRODUCT(--(LEN(Working!F2:F{ROWS+1})>0))', "5B6780")]
    for i, (name, f, color) in enumerate(cards):
        a, b = d.cell(5, 2 + i, f), d.cell(6, 2 + i, name)
        a.font, b.font = Font(size=26, bold=True, color=color), Font(color=INK, bold=True)
        for c in (a, b):
            c.fill, c.alignment = fill(PALE), Alignment(horizontal="center", vertical="center")
    d.row_dimensions[5].height = 42

    header(d, 8, ["Project", "Tasks", "Done", "Overdue", "Progress"], 2)
    for i, name in enumerate(PROJECTS):
        r = 9 + i
        T = f"'Import tasks'!$B$2:$B${ROWS+1}"
        d[f"B{r}"] = name
        d[f"C{r}"] = f"=COUNTIFS({T},B{r})"
        d[f"D{r}"] = f"=COUNTIFS({T},B{r},'Import tasks'!$F$2:$F${ROWS+1},\"Done\")"
        d[f"E{r}"] = f"=COUNTIFS({T},B{r},Working!$B$2:$B${ROWS+1},1)"
        d[f"F{r}"] = f"=IF(C{r}=0,0,D{r}/C{r})"
        d[f"F{r}"].number_format = "0%"
    d.conditional_formatting.add("F9:F13", DataBarRule("num", 0, "num", 1, color=BLUE))
    d.conditional_formatting.add("E9:E13", FormulaRule(formula=["E9>0"], font=Font(bold=True, color=RED)))

    header(d, 16, ["Overdue task", "Project", "Person", "Due date", "Days late"], 2)
    for i in range(1, 13):
        r = 16 + i
        m = f"MATCH({i},Working!$D$2:$D${ROWS+1},0)"
        col = lambda c: f"INDEX('Import tasks'!${c}$2:${c}${ROWS+1},{m})"
        d[f"B{r}"] = f'=IFERROR({col("C")},"")'
        d[f"C{r}"] = f'=IFERROR({col("B")},"")'
        d[f"D{r}"] = f'=IFERROR(INDEX(\'Import people\'!$B$2:$B$200,MATCH({col("D")},\'Import people\'!$A$2:$A$200,0)),IF(B{r}="","","Unknown"))'
        d[f"E{r}"] = f'=IFERROR({col("E")},"")'
        d[f"E{r}"].number_format = "dd mmm yyyy"
        d[f"F{r}"] = f'=IF(E{r}="","",$C$3-E{r})'
        d[f"F{r}"].number_format = "0"
    d["B30"] = '=IF(B5>12,"Showing the 12 oldest of "&B5&" overdue tasks. The Export sheet has them all.","")'
    d.freeze_panes = "A5"

    # Export: every open task, ready to save as CSV
    header(x, 1, ["Task ID", "Project", "Task", "Person", "Due date", "Status", "Overdue"])
    for i in range(1, ROWS + 1):
        r = i + 1
        m = f"MATCH({i},Working!$E$2:$E${ROWS+1},0)"
        for c, s in (("A", "A"), ("B", "B"), ("C", "C"), ("E", "E"), ("F", "F")):
            x[f"{c}{r}"] = f"=IFERROR(INDEX('Import tasks'!${s}$2:${s}${ROWS+1},{m}),\"\")"
        x[f"D{r}"] = f"=IFERROR(INDEX('Import people'!$B$2:$B$200,MATCH(INDEX('Import tasks'!$D$2:$D${ROWS+1},{m}),'Import people'!$A$2:$A$200,0)),IF(A{r}=\"\",\"\",\"Unknown\"))"
        x[f"E{r}"].number_format = "yyyy-mm-dd"
        x[f"G{r}"] = f'=IF(A{r}="","",IF(INDEX(Working!$B$2:$B${ROWS+1},{m})=1,"Yes","No"))'
    widths(x, [10, 20, 24, 18, 14, 14, 10])
    for ws in (t, p, w, x):
        ws.freeze_panes = "A2"
    wb.save(path)


if __name__ == "__main__":
    build(HERE / "deadline_dashboard.xlsx")
    print("Saved deadline_dashboard.xlsx")
