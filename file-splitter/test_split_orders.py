"""Splits small order files and checks that no order is lost.

Run:  python file-splitter/test_split_orders.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent


def run(*regions):
    """One order per region. Returns {file name: number of orders}."""
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        shutil.copy(HERE / "split_orders.py", folder)
        rows = [f"SO-{number},2026-10-01,{region},Desk Lamp,1,10.00" for number, region in enumerate(regions, 1)]
        (folder / "all_orders.csv").write_text("\n".join(["Order,Date,Region,Product,Quantity,Total", *rows]), encoding="utf-8")
        subprocess.run([sys.executable, "split_orders.py"], cwd=folder, check=True, capture_output=True)
        return {file.stem: len(pd.read_excel(file)) for file in (folder / "output").glob("*.xlsx")}


class SplitOrders(unittest.TestCase):
    def test_one_file_per_region(self):
        self.assertEqual(run("North", "South", "North"), {"North": 2, "South": 1, "Summary": 2})

    def test_region_with_a_slash(self):
        self.assertEqual(run("North/South"), {"North-South": 1, "Summary": 1})

    def test_orders_without_a_region_are_kept(self):
        self.assertEqual(run("North", ""), {"North": 1, "No region": 1, "Summary": 2})

    def test_names_that_differ_only_in_capitals(self):
        files = run("North", "north")
        self.assertEqual(len(files), 3)
        self.assertEqual(sum(files.values()) - files["Summary"], 2)

    def test_region_called_summary(self):
        self.assertEqual(run("Summary"), {"Summary": 1, "Summary (2)": 1})


if __name__ == "__main__":
    unittest.main()
