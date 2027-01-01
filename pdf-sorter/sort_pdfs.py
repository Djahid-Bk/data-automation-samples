"""SAMPLE PROJECT: rename PDFs from the text inside them and sort them into folders.

Uses the made-up invoices from the PDF invoices sample. The original files are never changed: copies go to "sorted".
Run:   python sort_pdfs.py
Needs: pip install pypdf openpyxl
"""
import re
import shutil
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from pypdf import PdfReader

HERE = Path(__file__).parent
OUT = HERE / "sorted"
NUMBER = r"(?:Invoice number:|Invoice No\.|INV #)\s*(\S+)"
DATE = r"(?:Invoice date:|Date:|Issued:)\s*(.+)"


def read_date(text):
    for style in ("%Y-%m-%d", "%d/%m/%Y", "%d %B %Y"):
        try:
            return datetime.strptime(text.strip(), style).date()
        except ValueError:
            pass
    return None


def safe(text):
    return re.sub(r'[<>:"/\\|?*]', "-", text).strip(" .")


rows = []
for file in sorted((HERE.parent / "pdf-invoices-to-excel/invoices").glob("*.pdf")):
    try:
        text, problem = "\n".join(page.extract_text() for page in PdfReader(file).pages).strip(), "Name or date not found"
    except Exception:  # Broken or password-protected: keep a copy to check, and carry on.
        text, problem = "", "Could not be opened"
    number, day = re.search(NUMBER, text, re.M), re.search(DATE, text, re.M)
    date = read_date(day.group(1)) if day else None
    if number and date:
        supplier = safe(text.splitlines()[0])
        folder, name, note = supplier, f"{date} - {supplier} - {safe(number.group(1))}.pdf", "OK"
    else:
        folder, name, note = "To check", file.name, problem
    target = OUT / folder / name
    if any(row[2] == f"{folder}/{name}" for row in rows):
        target, note = OUT / "To check" / file.name, "Same details as another file"
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(file, target)
    rows.append([file.name, note, target.relative_to(OUT).as_posix()])

book = Workbook()
sheet = book.active
sheet.title = "File list"
sheet.append(["Old name", "Result", "New place and name"])
for row in rows:
    sheet.append(row)
for cell in sheet[1]:
    cell.font, cell.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E78")
for column, width in zip("ABC", (20, 28, 80)):
    sheet.column_dimensions[column].width = width
sheet.freeze_panes = "A2"
book.save(HERE / "file_list.xlsx")
print(f"Sorted {len(rows)} PDFs. To check: {sum(row[1] != 'OK' for row in rows)}")
