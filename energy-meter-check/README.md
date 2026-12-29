# Energy meter data check

A sample tool that cleans a year of 15-minute meter readings and compares them with the utility bills.
The building and all numbers are made up.

**What it does**
- Finds repeated readings, gaps, negative values and impossible spikes
- Fills gaps of up to 2 hours and marks them as estimated
- Leaves longer gaps empty and lists them as a question, instead of guessing
- Compares usage (kWh) and peak power (kW) with each bill and flags what doesn't match
- Shows a typical weekday and weekend

**Run it**

    pip install pandas openpyxl
    python make_example_data.py
    python check_meter_data.py meter_readings.csv utility_bills.csv

The result is `meter_report.xlsx` with four sheets: Bill check, Issues found, Typical day and Clean readings.

Times are treated as standard time all year. If a real file uses daylight saving time, that must be converted first.
