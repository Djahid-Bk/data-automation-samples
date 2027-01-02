# Festival report: dashboard numbers into slides

A sample project with made-up data. A script reads five dashboard exports and builds a six-slide year-end report as a PDF.

- Compares 2026 with 2025: visits by day, tickets, seats filled and survey answers.
- Every slide names the export its numbers came from.
- It adds up the rows and compares them with the dashboard's own totals. One total in the example is wrong on purpose, and the last slide points it out instead of hiding it.

Open `festival_report_sample.pdf` to see the result.

To build it again:

```
pip install playwright
playwright install chromium
python build_report.py
```
