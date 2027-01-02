# Data automation samples

Small projects that turn websites and messy files into clean Excel files, answer new leads, and show data in the browser. There are also small-business websites you can try.

These are sample projects, not client work. The data is made up, except in the two web scraping samples, which use public practice websites, and the company research sample, which uses public company information.

## Find what you need

| You want to | Samples |
|---|---|
| Get data from websites | [Website price list](#1-website-price-list), [Website table to Excel](#4-website-table-to-excel), [Shop price watch](#21-shop-price-watch), [Price change tracker](#7-price-change-tracker), [Broken link finder](#22-broken-link-finder), [Website check](#24-website-check), [Company research shortlist](#15-company-research-shortlist) |
| Read PDFs | [PDF invoices to Excel](#5-pdf-invoices-to-excel), [PDF sorter](#12-pdf-sorter), [Invoice reader](#30-invoice-reader) |
| Clean and compare files | [Messy files cleanup](#2-messy-files-cleanup), [Duplicate company finder](#8-duplicate-company-finder), [Supplier list cleanup](#10-supplier-list-cleanup), [File splitter](#11-file-splitter), [Payment matching](#6-payment-matching), [Energy meter data check](#19-energy-meter-data-check), [Spreadsheet cleaner](#27-spreadsheet-cleaner) |
| Reports and trackers | [Sales report](#3-sales-report), [Stock tracker](#9-stock-tracker), [Deadline dashboard](#20-deadline-dashboard), [Job hours from texts](#31-job-hours-from-texts), [Festival report slides](#32-festival-report-slides) |
| Automations | [Lead follow-up in n8n](#13-lead-follow-up-in-n8n), [Appointment reminders in n8n](#29-appointment-reminders-in-n8n) |
| Websites you can play with | [Tile shop website](#16-tile-shop-website), [Cake shop website](#17-cake-shop-website), [Curtain shop website](#18-curtain-shop-website), [Garage website with a 3D car](#25-garage-website-with-a-3d-car), [Ramadan menu website](#26-ramadan-menu-website), [Fence planner in 3D](#28-fence-planner-in-3d), [3D office scene](#14-3d-office-scene), [Ten of Me, a 3D browser game](#23-ten-of-me-a-3d-browser-game) |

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

## 4. Website table to Excel

![Website table to Excel](images/website-table-to-excel.png)

Collects a table spread over many pages of [scrapethissite.com](https://www.scrapethissite.com/pages/), a website made for practising web scraping, and saves all 582 rows in one Excel file.

```
python website-table-to-excel/collect_table.py
```

## 5. PDF invoices to Excel

![PDF invoices to Excel](images/pdf-invoices-to-excel.png)

Reads 12 invoices in three layouts, saves the details and 38 item lines in Excel, and marks an invoice whose total does not add up. It works with PDFs that contain real text, not scanned photos.

```
python pdf-invoices-to-excel/read_invoices.py
```

## 6. Payment matching

![Payment matching](images/payment-matching.png)

Compares 120 orders with the payments received and lists missing, wrong and double payments, plus payments for unknown orders.

```
python payment-matching/match_payments.py
```

## 7. Price change tracker

![Price change tracker](images/price-change-tracker.png)

Compares two price lists and shows which products are cheaper, more expensive, new or removed.

```
python price-change-tracker/compare_prices.py
```

## 8. Duplicate company finder

![Duplicate company finder](images/duplicate-company-finder.png)

Groups rows that are likely the same company written in different ways, and shows the reason. Nothing is deleted: a person approves the result.

```
python duplicate-company-finder/find_duplicates.py
```

## 9. Stock tracker

![Stock tracker](images/stock-tracker.png)

Builds an Excel stock tracker with working formulas, drop-down lists and an "Order now" mark for items that are running low.

```
python stock-tracker/build_tracker.py
```

## 10. Supplier list cleanup

![Supplier list cleanup](images/supplier-list-cleanup.png)

Fixes the codes, names, colours and prices in a messy supplier list. Rows without a readable price go on a separate sheet instead of being guessed.

Result: 128 rows read, 8 repeats removed, 3 to check, 117 clean products.

```
python supplier-list-cleanup/clean_supplier_list.py
```

## 11. File splitter

![File splitter](images/file-splitter.png)

Splits one big order file into one Excel file per region, plus a summary. It checks that no order is lost.

```
python file-splitter/split_orders.py
```

## 12. PDF sorter

![PDF sorter](images/pdf-sorter.png)

Reads the supplier, date and number inside each PDF invoice, then makes a renamed copy in the right folder. The original files stay unchanged, and unclear files go to a "To check" folder.

```
python pdf-sorter/sort_pdfs.py
```

## 13. Lead follow-up in n8n

![Lead follow-up in n8n](images/n8n-lead-follow-up.png)

A workflow for a made-up plumbing company. A missed call or a website form comes in, and the workflow checks the contact details, sorts the request and writes the first reply. Emergencies go to a person, repeats are ignored, and people who ask to stop get no more messages unless it is an emergency. It offers times but never says a visit is booked.

It uses simple rules, not AI, and the "send" step is a demo: nothing is really sent. [Watch the 45-second video](n8n-lead-follow-up/lead-follow-up-demo.mp4): the replies come from the running workflow, and the blue boxes were added to show the path.

Import `n8n-lead-follow-up/lead-follow-up.workflow.json` into n8n, activate it, then run the 12 tests:

```
python n8n-lead-follow-up/test_workflow.py
```

## 14. 3D office scene

![3D office scene](images/3d-office-scene.png)

Three animated characters work at their desks and ask for help when they need it. Python runs in the browser with PyScript and decides what they do. Three.js draws the scene.

To open it on your computer, start a small server and go to http://localhost:8000:

```
python -m http.server --directory 3d-office-scene
```

## 15. Company research shortlist

![Company research shortlist](images/company-research.png)

A small research sample for a made-up product, a sensor that warns of pump problems early. It lists five real companies and one trade show, with a priority, a reason, a risk and a source for each. Companies that already sell something similar are marked as competitors. The facts were checked on 29 December 2026, and nobody was contacted.

The script only writes the finished research into a formatted Excel file:

```
python company-research/make_sample.py
```

## 16. Tile shop website

![Tile shop website](images/tile-shop-website.png)

A one-page website for a made-up tile shop. Visitors paint one tile and watch a whole 3D wall copy it, fire the glaze, then set the size of their wall and see the number of boxes and the price. It is one HTML file and works on computer and phone.

Open `tile-shop-website/index.html` in a browser. The prices are examples, and the contact form does not send anything.

## 17. Cake shop website

![Cake shop website](images/cake-shop-website.png)

A one-page website for a made-up cake shop. Visitors decorate a 3D cake by tapping it, choose the icing and sponge, cut a slice to see inside, light the candles and blow them out. The price updates as they go. It is one HTML file and works on computer and phone.

Open `cake-shop-website/index.html` in a browser with an internet connection. The prices are examples, and the order form does not send anything.

## 18. Curtain shop website

![Curtain shop website](images/curtain-shop-website.png)

A one-page website for a made-up curtain maker. Visitors pull curtains that move like real cloth, change the time of day, then enter their window size and see the fabric needed and the price. It is one HTML file and works on computer and phone.

Open `curtain-shop-website/index.html` in a browser. The prices are examples, and the swatch form does not send anything.

## 19. Energy meter data check

![Energy meter data check](images/energy-meter-check.png)

Cleans a year of 15-minute meter readings and compares them with the power bills. It finds gaps, repeats, spikes and negative readings, estimates only short gaps, and flags bills whose usage or peak doesn't match. The building and all numbers are made up.

```
cd energy-meter-check
python make_example_data.py
python check_meter_data.py meter_readings.csv utility_bills.csv
```

## 20. Deadline dashboard

![Deadline dashboard](images/deadline-dashboard.png)

Paste two sheets and see what is late, what is due this week and how far each project is. A separate export sheet lists every open task. It works in Google Sheets with normal formulas and no macros. All names and tasks are made up.

Open `deadline-dashboard/deadline_dashboard.xlsx` in Google Sheets or Excel.

## 21. Shop price watch

![Shop price watch](images/shop-price-watch.png)

Reads the public product lists of Shopify and WooCommerce shops and saves every product, or only what changed since the last check: price up or down, out of stock, back in stock, new and removed products. The example comes from a test with a made-up shop.

See `shop-price-watch/example_changes.csv` for an example result.

## 22. Broken link finder

![Broken link finder](images/broken-link-finder.png)

Reads the pages of a website and checks every link, image, script and stylesheet. For each problem it gives the page it is on, the link's text and how many pages have it. Links that only refuse automatic checks are kept apart. The example comes from a test website with known problems.

See `broken-link-finder/example_report.csv` for an example result.

## 23. Ten of Me, a 3D browser game

![Ten of Me](images/ten-of-me-game.png)

A small 3D puzzle game played on a stopwatch. Each life lasts 10 seconds, then time rewinds and your past self repeats what you did, so you can hold gates open for yourself. It has ten levels, sound, and controls for touch and keyboard. It is one HTML file and works on computer and phone.

Open `ten-of-me-game/index.html` in a browser with an internet connection.

## 24. Website check

![Website check](images/website-check.png)

Reads up to 25 pages of a website and writes a short report of what to fix first: broken contact forms, email links that go nowhere, dead links and pictures, pages with no phone layout, old holiday notices and phone numbers that don't match. It never sends a form or changes the website. The example comes from a made-up shop with seven planted faults, and it finds all seven.

Run `python website-check/check_site.py demo`, or open `website-check/report.html` to see an example result.

## 25. Garage website with a 3D car

![Garage website](images/garage-website.png)

A one-page website for a made-up garage. Visitors raise a 3D car on a lift, look underneath and pick a part, such as the brakes or the exhaust. Each part shows an example price and can be added to a booking. It is one HTML file and works on computer and phone.

Open `garage-website/index.html` in a browser with an internet connection. The prices are examples, and the booking form does not send anything.

## 26. Ramadan menu website

![Ramadan menu website](images/ramadan-menu-website.png)

A one-page menu for a made-up caterer. Visitors choose dishes and guests, and the table fills up while the amounts and total update. A button lights the lanterns for the evening view. It is one HTML file and works on computer and phone.

Open `ramadan-menu-website/index.html` in a browser. The prices are examples, and the order form does not send anything.

## 27. Spreadsheet cleaner

![Spreadsheet cleaner](images/spreadsheet-cleaner.png)

A page that cleans a CSV file in the browser. It fixes extra spaces, name and email casing, dates, prices, empty rows and repeated rows. Every changed cell is marked and shows what it was before. Anything it cannot read, such as "next week" in a date column, is left alone and marked for a person to check. The file is not uploaded anywhere.

[Try it](https://djahid-bk.github.io/fresh-sheet/), or open `spreadsheet-cleaner/index.html` in a browser. The starting data is made up.

## 28. Fence planner in 3D

![Fence planner](images/fence-planner.png)

A one-page website for a made-up fence builder. Visitors drag the corners of a 3D garden, choose a fence, height, colour and gate, and see the parts list and price change. It is one HTML file and works on computer and phone.

[Try it](https://djahid-bk.github.io/fence-planner/), or open `fence-planner/index.html` in a browser with an internet connection. The prices are examples.

## 29. Appointment reminders in n8n

![Appointment reminders](images/appointment-reminders.png)

An n8n workflow for a made-up dental clinic. It texts people the day before, reads their YES or NO, and offers a cancelled place to the next person on the waiting list. Replies it does not understand go to the front desk, and STOP ends the texts. It uses simple rules, and nothing is really sent in this demo.

- [Try the page](https://djahid-bk.github.io/clinic-reminders/): answer as the patient and move the clock. It shows the same rules for one example day.
- `n8n-appointment-reminders/appointment-reminders.workflow.json`: import this into n8n.
- `test_workflow.py`: 26 checks, including double bookings, late answers, repeated checks and bad phone numbers. Activate the workflow in n8n, then run `python n8n-appointment-reminders/test_workflow.py`.

Tested with n8n 2.50. Times are kept in one clinic's local time. The diary is kept in the workflow itself, which suits a demo; a real clinic would use its own calendar or a database.

## 30. Invoice reader

![Invoice reader](images/paper-to-rows.png)

A page with three made-up invoices in three layouts, one of them German. Change any number on the paper and the spreadsheet updates. It finds each value by reading the printed words and where they sit, puts dates and numbers into one style, and checks the sums. If a number is smudged, it leaves the cell empty and says so. One invoice has a wrong total on purpose.

[Try it](https://djahid-bk.github.io/paper-to-rows/), or open `paper-to-rows/index.html` in a browser. It reads these three layouts; other invoices need their own rules. For real PDF files, see [PDF invoices to Excel](pdf-invoices-to-excel).

`python paper-to-rows/test_page.py` opens the page at computer and phone size and runs 7 checks at each. It needs Playwright (`pip install playwright`, then `playwright install chromium`).

## 31. Job hours from texts

![Job hours](images/job-hours.png)

Workers text their hours in their own words, such as "7 to 3:30 at the school, half hour lunch". The page works out the hours and the job, and a tape measure for each job shows how much of the bid is used. When the hours or the job are missing, a number is only a guess, or the same text comes twice, it asks before adding anything. The log downloads as a CSV file.

[Try it](https://djahid-bk.github.io/job-hours/), or open `job-hours/index.html` in a browser. The company and jobs are made up, and no real texts are sent. It uses simple rules for English texts and these four jobs.

`python job-hours/test_page.py` runs 34 checks at computer size and again at phone size. It needs Playwright, like the invoice reader above.

## 32. Festival report slides

![Festival report slides](images/event-report-slides.png)

Turns five dashboard exports into a six-slide year-end report. It compares two years, names the source on every slide, and points out a dashboard total that does not match its rows. The festival and the numbers are made up.

Open `event-report-slides/festival_report_sample.pdf` to see it.

## Setup

You need Python 3. Install the tools with:

```
pip install -r requirements.txt
```

Folders with a `test_` file have checks you can run, for example `python payment-matching/test_match_payments.py`.
