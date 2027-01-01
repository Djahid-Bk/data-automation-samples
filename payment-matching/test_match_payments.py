"""Runs the program on small made-up files and checks the result.

Run:  python payment-matching/test_match_payments.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent


def run(orders, payments):
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        (folder / "input").mkdir()
        shutil.copy(HERE / "match_payments.py", folder)
        (folder / "input/orders.csv").write_text("Order ID,Order date,Order total\n" + orders, encoding="utf-8")
        (folder / "input/payments.csv").write_text("Payment ID,Order ref,Paid on,Amount,Fee\n" + payments, encoding="utf-8")
        subprocess.run([sys.executable, "match_payments.py"], cwd=folder, check=True, capture_output=True)
        book = pd.read_excel(folder / "payment_check.xlsx", sheet_name=None)
        return book["All orders"].set_index("Order ID"), book["Problems"]


class MatchPayments(unittest.TestCase):
    def test_usual_results(self):
        table, problems = run("A1,2026-11-01,100\nA2,2026-11-01,50\nA3,2026-11-01,70\nA4,2026-11-01,30\n",
                              "P1, a1,2026-11-02,100,1\nP2,A2,2026-11-02,45,1\nP3,A3,2026-11-02,70,1\nP4,A3,2026-11-03,70,1\n")
        self.assertEqual(list(table["Status"]), ["Matched", "Wrong amount", "Paid twice", "Not paid"])
        self.assertEqual(len(problems), 3)

    def test_payment_without_an_order_number_is_listed(self):
        table, problems = run("A1,2026-11-01,100\n", "P1,A1,2026-11-02,100,1\nP2,,2026-11-02,55,1\nP3,  ,2026-11-02,20,1\n")
        self.assertEqual(table["Paid"].sum(), 175)
        self.assertEqual(list(problems["Status"]), ["Unknown order", "Unknown order"])

    def test_two_payments_that_add_up_are_not_called_paid_twice(self):
        table, problems = run("A1,2026-11-01,100\n", "P1,A1,2026-11-02,60,1\nP2,A1,2026-11-09,40,1\n")
        self.assertEqual(table.loc["A1", "Status"], "Paid in parts")
        self.assertEqual(len(problems), 0)

    def test_two_payments_that_fall_short_are_a_wrong_amount(self):
        table, _ = run("A1,2026-11-01,100\n", "P1,A1,2026-11-02,30,1\nP2,A1,2026-11-09,40,1\n")
        self.assertEqual(table.loc["A1", "Status"], "Wrong amount")


if __name__ == "__main__":
    unittest.main()
