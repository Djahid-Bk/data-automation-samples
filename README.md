# Data automation samples

Three small Python projects that turn websites and messy files into clean Excel files.

These are sample projects, not client work. They were built with the help of AI tools. All names, orders and sales in the data are made up.

## 1. Website price list

![Website to Excel](images/website-price-list.png)

Collects 1,000 products from [books.toscrape.com](https://books.toscrape.com), a website made for practising web scraping, and saves them in Excel with a summary by category. If the number collected does not match the total shown on the website, it saves nothing and shows an error.

```
python website-price-list/collect_prices.py
```

## 2. Messy files cleanup

![Messy files cleanup](images/messy-files-cleanup.png)

Combines three files with different columns, dates and number styles into one clean list. It removes exact repeats and puts unclear rows on a separate sheet for a person to check.

Result: 132 rows read, 9 repeats removed, 4 rows to check, 119 clean orders.

```
python messy-files-cleanup/clean_orders.py
```

## 3. Sales report

![Sales report](images/sales-report.png)

Turns monthly CSV files into one Excel report with totals and charts. Add a new month to `sales files`, run it again, and the report is rebuilt with that month included.

```
python sales-report/make_report.py
```

## Setup

You need Python 3. Install the tools with:

```
pip install -r requirements.txt
```
