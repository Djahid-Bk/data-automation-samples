"""Cleans small order files and checks where each order goes.

Run:  python messy-files-cleanup/test_clean_orders.py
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
    """Takes rows for the online shop file. Returns the clean orders and the ones to check."""
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        shutil.copytree(HERE / "input", folder / "input")
        shutil.copy(HERE / "clean_orders.py", folder)
        (folder / "input" / "online_shop.csv").write_text(
            "\n".join(["Order ID,Order Date,Customer,Product,Qty,Total", *rows]), encoding="utf-8")
        subprocess.run([sys.executable, "clean_orders.py"], cwd=folder, check=True, capture_output=True)
        sheets = pd.read_excel(folder / "clean_orders.xlsx", sheet_name=["Clean orders", "Needs checking"])
        return [sheet[sheet["Source file"] == "online_shop.csv"] for sheet in sheets.values()]


class CleanOrders(unittest.TestCase):
    def test_tidy_order(self):
        clean, check = run("t-1,11/23/2026,  IVAN petrov ,usb cable,4,$516.00")
        self.assertEqual(clean.iloc[0][["Order ID", "Customer", "Product", "Quantity", "Total"]].tolist(),
                         ["T-1", "Ivan Petrov", "USB Cable", 4, 516])
        self.assertEqual(len(check), 0)

    def test_missing_customer_is_checked(self):
        clean, check = run("T-1,11/23/2026,,Desk Lamp,4,$516.00")
        self.assertEqual((len(clean), len(check)), (0, 1))
        self.assertEqual(check.iloc[0]["Problem"], "Missing or invalid: Customer")

    def test_half_a_product_is_checked(self):
        clean, check = run("T-1,11/23/2026,Ivan Petrov,Desk Lamp,1.5,$30.00")
        self.assertEqual((len(clean), len(check)), (0, 1))

    def test_exact_repeat_is_removed(self):
        clean, check = run(*["T-1,11/23/2026,Ivan Petrov,Desk Lamp,1,$30.00"] * 2)
        self.assertEqual((len(clean), len(check)), (1, 0))


if __name__ == "__main__":
    unittest.main()
