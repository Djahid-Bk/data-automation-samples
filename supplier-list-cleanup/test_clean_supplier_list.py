"""Runs the program on small made-up lists and checks the prices.

Run:  python supplier-list-cleanup/test_clean_supplier_list.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent


def run(*rows):
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        shutil.copy(HERE / "clean_supplier_list.py", folder)
        table = pd.DataFrame(rows, columns=["code", "description", "group", "price"])
        table.to_csv(folder / "supplier_list.csv", index=False, encoding="utf-8")
        subprocess.run([sys.executable, "clean_supplier_list.py"], cwd=folder, check=True, capture_output=True)
        book = pd.read_excel(folder / "product_list.xlsx", sheet_name=None)
        return book["Products"], book["Please check"]


def price(text):
    """The price the program gives one product, or None when it asks a person to check."""
    clean, check = run(["hb-1", "Lamp - Green", "Light", text], ["hb-2", "Chair - Grey", "Furniture", "10.00"])
    return float(clean.iloc[0]["Price (EUR)"]) if len(clean) == 2 else None


class CleanSupplierList(unittest.TestCase):
    def test_usual_prices(self):
        self.assertEqual(price("€120.62"), 120.62)
        self.assertEqual(price("13,68 EUR"), 13.68)

    def test_thousands(self):
        self.assertEqual(price("1,045.90"), 1045.90)
        self.assertEqual(price("1.045,90 EUR"), 1045.90)
        self.assertEqual(price("1,234,567.5"), 1234567.5)

    def test_unclear_prices_are_not_guessed(self):
        for text in ("1,250", "1.250", "call us", "-5.00", "1,04,5.9"):
            self.assertIsNone(price(text), text)

    def test_a_row_without_a_code_goes_to_checking(self):
        clean, check = run(["", "Lamp - Green", "Light", "9.00"], ["hb-2", "Chair - Grey", "Furniture", "10.00"])
        self.assertEqual(list(clean["SKU"]), ["HB-2"])
        self.assertEqual(list(check["Product"]), ["Lamp"])


if __name__ == "__main__":
    unittest.main()
