"""Checks small sets of meter readings against a bill.

Run:  python energy-meter-check/test_check_meter_data.py
"""
import io
import unittest

import pandas as pd

from check_meter_data import check


def run(last_reading, **changes):
    """Two weeks of steady readings (1 kWh every 15 minutes) up to last_reading, and a bill for both weeks."""
    times = pd.date_range("2026-03-01", last_reading, freq="15min")
    table = pd.DataFrame({"timestamp": times, "kwh": 1.0})
    bill = {"start": "2026-03-01", "end": "2026-03-14", "billed_kwh": 1344, "billed_peak_kw": 4, **changes}
    result = check(io.StringIO(table.to_csv(index=False)), io.StringIO(pd.DataFrame([bill]).to_csv(index=False)))
    return result[0].iloc[0]


class MeterCheck(unittest.TestCase):
    def test_correct_bill(self):
        self.assertEqual(run("2026-03-14 23:45")["Result"], "Matches")

    def test_wrong_usage(self):
        self.assertEqual(run("2026-03-14 23:45", billed_kwh=1600)["Result"], "Check usage")

    def test_readings_stop_before_the_bill_ends(self):
        self.assertEqual(run("2026-03-13 23:45")["Result"], "Cannot confirm: 96 readings missing")

    def test_bill_without_any_readings(self):
        bill = run("2026-03-14 23:45", start="2026-04-01", end="2026-04-02")
        self.assertEqual(bill["Result"], "Cannot confirm: 192 readings missing")


if __name__ == "__main__":
    unittest.main()
