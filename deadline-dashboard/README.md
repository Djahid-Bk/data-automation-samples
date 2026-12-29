# Deadline dashboard for Google Sheets and Excel

A sample project with made-up data. Two imported sheets become one dashboard and one export sheet.

- **Import tasks** and **Import people**: paste the newest rows here.
- **Dashboard**: overdue, due in 7 days, open and done, progress for each project, and the oldest late tasks first.
- **Export**: every open task with the person's name, ready to save as CSV.
- **Working**: helper formulas. It also marks repeated task IDs, missing due dates and unknown people.

It uses normal formulas, no macros, and covers up to 300 tasks. I tested it in Google Sheets with the example data and with three rows that were wrong on purpose.

## Try it
Open `deadline_dashboard.xlsx` in Google Sheets or Excel. The check date is fixed to 15 January 2027 so the example always shows the same result. Type `=TODAY()` in the yellow cell to use the current date.

To build the file again:

```
pip install openpyxl
python build_dashboard.py
```
