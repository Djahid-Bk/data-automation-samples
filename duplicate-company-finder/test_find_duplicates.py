"""Runs the program on small made-up lists and checks the groups.

Run:  python duplicate-company-finder/test_find_duplicates.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent


def groups(*companies):
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        (folder / "input").mkdir()
        shutil.copy(HERE / "find_duplicates.py", folder)
        rows = [{"Row": n, "Company": c[0], "City": c[1], "Website": c[2] if len(c) > 2 else ""} for n, c in enumerate(companies, 1)]
        pd.DataFrame(rows).to_csv(folder / "input/companies.csv", index=False, encoding="utf-8")
        subprocess.run([sys.executable, "find_duplicates.py"], cwd=folder, check=True, capture_output=True)
        found = pd.read_excel(folder / "duplicates.xlsx", sheet_name="Likely repeats")
        return sorted(sorted(group["Row"]) for _, group in found.groupby("Group"))


class FindDuplicates(unittest.TestCase):
    def test_same_company_written_differently(self):
        self.assertEqual(groups(("Harbour Foods Ltd", "Leeds"), ("HARBOUR FOODS Limited", "Leeds"), ("Oak Tools", "Leeds")), [[1, 2]])

    def test_same_website(self):
        self.assertEqual(groups(("Oak", "Leeds", "https://www.oak.example/"), ("Oak Tools", "York", "oak.example")), [[1, 2]])

    def test_different_arabic_names_stay_apart(self):
        self.assertEqual(groups(("شركة النور", "Algiers"), ("مخبزة السلام", "Algiers"), ("مكتبة الأمل", "Algiers")), [])

    def test_same_arabic_name_is_grouped(self):
        self.assertEqual(groups(("شركة النور", "Algiers"), ("شركة  النور", "Algiers"), ("مخبزة السلام", "Algiers")), [[1, 2]])

    def test_accents_do_not_matter(self):
        self.assertEqual(groups(("Café Été", "Lyon"), ("Cafe Ete", "Lyon")), [[1, 2]])

    def test_names_with_nothing_to_compare_stay_apart(self):
        self.assertEqual(groups(("Ltd", "Leeds"), ("---", "Leeds")), [])


if __name__ == "__main__":
    unittest.main()
