"""Turn a messy supplier price list into a clean product list.
Rows without a readable code or price go on a separate sheet instead of being guessed."""
import re
from pathlib import Path
import pandas as pd
from openpyxl.styles import Font, PatternFill

HERE = Path(__file__).parent
raw = pd.read_csv(HERE / "supplier_list.csv", dtype=str, keep_default_na=False)

def code(text):
    found = re.match(r"\s*([A-Za-z]+)[\s-]*(\d+)", text)
    return f"{found[1].upper()}-{found[2]}" if found else None

def price(text):
    """Read 120.62, 120,62, 1,045.90 and 1.045,90. "1,250" could be 1.25 or 1250, so it is not guessed."""
    text = re.sub(r"[^\d.,-]", "", text)
    if re.fullmatch(r"\d+([.,]\d{1,2})?", text):
        return float(text.replace(",", "."))
    if re.fullmatch(r"\d{1,3}(,\d{3})+\.\d{1,2}|\d{1,3}(\.\d{3})+,\d{1,2}", text):
        whole, cents = re.split(r"[.,](?=\d+$)", text)
        return float(re.sub(r"[.,]", "", whole) + "." + cents)
    return None

names = raw["description"].str.split().str.join(" ").str.title().str.split(" - ", expand=True)
out = pd.DataFrame({
    "SKU": raw["code"].map(code), "Product": names[0], "Colour": names[1],
    "Category": raw["group"].str.strip().str.title(), "Price (EUR)": raw["price"].map(price),
})
out = out.drop_duplicates().sort_values("SKU")
check = out[out["SKU"].isna() | out["Price (EUR)"].isna() | out.duplicated("SKU", keep=False)]
clean = out.drop(check.index)

with pd.ExcelWriter(HERE / "product_list.xlsx", engine="openpyxl") as book:
    for name, table in (("Products", clean), ("Please check", check)):
        table.to_excel(book, sheet_name=name, index=False)
        sheet = book.sheets[name]
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]:
            cell.font, cell.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E79")
        for letter, width in zip("ABCDE", (12, 20, 12, 14, 14)):
            sheet.column_dimensions[letter].width = width
        for cell in sheet["E"][1:]:
            cell.number_format = "0.00"
print(f"{len(raw)} rows read, {len(clean)} clean products, {len(raw) - len(out)} repeats removed, {len(check)} to check")
