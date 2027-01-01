"""Makes small PDF invoices, runs the program and checks the spreadsheet.

Run:  python pdf-invoices-to-excel/test_read_invoices.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent


def pdf(*lines):
    """A one-page PDF with one line of text under another."""
    text = "BT /F1 11 Tf 14 TL 50 780 Td " + " ".join(f"({line}) Tj T*" for line in lines) + " ET"
    parts = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
             "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
             f"<< /Length {len(text)} >>\nstream\n{text}\nendstream", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    data, places = "%PDF-1.4\n", []
    for number, part in enumerate(parts, 1):
        places.append(len(data))
        data += f"{number} 0 obj\n{part}\nendobj\n"
    table = "".join(f"{place:010} 00000 n \n" for place in places)
    return (data + f"xref\n0 6\n0000000000 65535 f \n{table}trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{len(data)}\n%%EOF").encode()


def invoice(number, items, net, tax, total, date="2026-11-03"):
    return pdf("Harrow Supplies", f"Invoice number: {number}", f"Invoice date: {date}", *items,
               f"Net: {net}", f"Tax 20%: {tax}", f"Total due: {total}")


def run(**files):
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        (folder / "invoices").mkdir()
        shutil.copy(HERE / "read_invoices.py", folder)
        for name, data in files.items():
            (folder / "invoices" / f"{name}.pdf").write_bytes(data)
        subprocess.run([sys.executable, "read_invoices.py"], cwd=folder, check=True, capture_output=True)
        return pd.read_excel(folder / "invoices.xlsx", sheet_name=None)


GOOD = invoice("H-1", ["Desk lamp | 2 x 10.00 | 20.00"], "20.00", "4.00", "24.00")


class ReadInvoices(unittest.TestCase):
    def test_usual_invoice(self):
        book = run(a=GOOD)
        self.assertEqual(list(book["Invoices"]["Check"]), ["OK"])
        self.assertEqual(list(book["Invoice lines"]["Amount"]), [20])

    def test_wrong_total_is_marked(self):
        book = run(a=invoice("H-2", ["Desk lamp | 2 x 10.00 | 20.00"], "20.00", "4.00", "34.00"))
        self.assertEqual(list(book["Invoices"]["Check"]), ["Check total"])

    def test_amounts_over_a_thousand_keep_their_line(self):
        book = run(a=invoice("H-3", ["Oak table | 3 x 1,100.00 | 3,300.00"], "3,300.00", "660.00", "3,960.00"))
        self.assertEqual(list(book["Invoice lines"]["Amount"]), [3300])
        self.assertEqual(list(book["Invoices"]["Check"]), ["OK"])

    def test_one_bad_file_does_not_stop_the_rest(self):
        book = run(a=GOOD, b=b"not a pdf", c=pdf("Holiday rota"), d=invoice("H-4", [], "0", "0", "0", "soon"))
        self.assertEqual(list(book["Invoices"]["Invoice"]), ["H-1"])
        self.assertEqual(list(book["Could not read"]["File"]), ["b.pdf", "c.pdf", "d.pdf"])


if __name__ == "__main__":
    unittest.main()
