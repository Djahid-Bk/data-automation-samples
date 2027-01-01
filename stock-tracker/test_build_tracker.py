"""Builds trackers from small files and checks that no movement is left out.

Run:  python stock-tracker/test_build_tracker.py
"""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).parent


def run(*movements):
    """Returns the rows on the Stock sheet and what the program said."""
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        (folder / "input").mkdir()
        shutil.copy(HERE / "build_tracker.py", folder)
        (folder / "input" / "products.csv").write_text("Item ID,Item,Opening stock,Reorder at,Unit cost\nIT-01,Desk lamp,30,25,47.28\n")
        (folder / "input" / "movements.csv").write_text("\n".join(["Date,Item ID,In or out,Quantity", *movements]))
        said = subprocess.run([sys.executable, "build_tracker.py"], cwd=folder, check=True, capture_output=True, text=True).stdout
        book = load_workbook(folder / "stock_tracker.xlsx")
        rows = [row for row in book["Stock"].iter_rows(min_row=2, values_only=True) if row[0]]
        book.close()
        return rows, said


class StockTracker(unittest.TestCase):
    def test_known_item(self):
        rows, _ = run("2026-10-01,IT-01,Out,4")
        self.assertEqual([row[0] for row in rows], ["IT-01"])

    def test_movement_with_an_unknown_code_is_shown(self):
        rows, said = run("2026-10-01,IT-01,Out,4", "2026-10-02,IT-1,Out,6")
        self.assertEqual([row[0] for row in rows], ["IT-01", "IT-1"])
        self.assertEqual(rows[1][7], "Check the code")
        self.assertIn("IT-1", said)

    def test_formulas_cover_every_movement(self):
        rows, _ = run(*["2026-10-01,IT-01,Out,1"] * 2500)
        self.assertGreater(int(re.search(r"D\$2:\$D\$(\d+)", rows[0][4]).group(1)), 2501)


if __name__ == "__main__":
    unittest.main()
