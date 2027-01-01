"""Compares small price lists and checks the result.

Run:  python price-change-tracker/test_compare_prices.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).parent


def run(monday, friday):
    """Takes {code: price as written}. Returns {code: (change, percent, result)}."""
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        (folder / "input").mkdir()
        shutil.copy(HERE / "compare_prices.py", folder)
        for name, prices in (("monday", monday), ("friday", friday)):
            rows = [f'{code},Lamp,"{price}"' for code, price in prices.items()]
            (folder / "input" / f"prices_{name}.csv").write_text("\n".join(["SKU,Product,Price", *rows]), encoding="utf-8")
        subprocess.run([sys.executable, "compare_prices.py"], cwd=folder, check=True, capture_output=True)
        book = load_workbook(folder / "price_changes.xlsx")
        rows = list(book.active.iter_rows(min_row=2, values_only=True))
        book.close()
        return {row[0]: row[4:] for row in rows}


class ComparePrices(unittest.TestCase):
    def test_changes(self):
        found = run({"A": "10.00", "B": "5.00", "C": "4.00"}, {"A": "8.00", "B": "5.00", "D": "3.00"})
        self.assertEqual({code: row[2] for code, row in found.items()}, {"A": "Cheaper", "C": "Removed", "D": "New"})
        self.assertEqual(found["A"][0], -2)
        self.assertAlmostEqual(found["A"][1], -0.2)

    def test_product_that_was_free(self):
        self.assertEqual(run({"A": "0.00"}, {"A": "5.00"})["A"], (5, None, "More expensive"))

    def test_price_over_a_thousand(self):
        self.assertEqual(run({"A": "1,250.00"}, {"A": "1,300.00"})["A"][0], 50)

    def test_missing_or_unclear_price_is_not_guessed(self):
        found = run({"A": "10.00", "B": "1,250"}, {"A": "", "B": "1,250"})
        self.assertEqual([row[2] for row in found.values()], ["Please check", "Please check"])


if __name__ == "__main__":
    unittest.main()
