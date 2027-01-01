"""Sorts a few PDFs, including a broken one, and checks the list.

Run:  python pdf-sorter/test_sort_pdfs.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).parent


INVOICES = HERE.parent / "pdf-invoices-to-excel" / "invoices"


def run(files):
    """Takes {file name: contents}. Returns {file name: (result, new place)}."""
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        (folder / "pdf-sorter").mkdir()
        shutil.copy(HERE / "sort_pdfs.py", folder / "pdf-sorter")
        inbox = folder / "pdf-invoices-to-excel" / "invoices"
        inbox.mkdir(parents=True)
        for name, data in files.items():
            (inbox / name).write_bytes(data)
        subprocess.run([sys.executable, "sort_pdfs.py"], cwd=folder / "pdf-sorter", check=True, capture_output=True)
        book = load_workbook(folder / "pdf-sorter" / "file_list.xlsx")
        rows = {row[0]: row[1:] for row in book.active.iter_rows(min_row=2, values_only=True)}
        book.close()
        for _, place in rows.values():
            assert (folder / "pdf-sorter" / "sorted" / place).exists()
        return rows


class SortPdfs(unittest.TestCase):
    good = (INVOICES / "invoice_01.pdf").read_bytes()

    def test_good_invoice_is_renamed(self):
        result, place = run({"a.pdf": self.good})["a.pdf"]
        self.assertEqual(result, "OK")
        self.assertNotIn("To check", place)

    def test_broken_file_does_not_stop_the_rest(self):
        found = run({"a.pdf": b"not really a pdf", "b.pdf": self.good})
        self.assertEqual(found["a.pdf"], ("Could not be opened", "To check/a.pdf"))
        self.assertEqual(found["b.pdf"][0], "OK")

    def test_same_invoice_twice(self):
        found = run({"a.pdf": self.good, "b.pdf": self.good})
        self.assertEqual(found["b.pdf"], ("Same details as another file", "To check/b.pdf"))


if __name__ == "__main__":
    unittest.main()
