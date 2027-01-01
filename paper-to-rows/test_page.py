"""Opens the page in a browser, changes the invoices and checks the spreadsheet.

Needs Playwright:  pip install playwright  and  playwright install chromium
Run:  python paper-to-rows/test_page.py
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGE = (Path(__file__).parent / "index.html").resolve().as_uri()


def rows(page):
    return page.evaluate("[...document.querySelectorAll('#rows tr')].map(r => [...r.cells].map(c => c.textContent))")


def notes(page):
    return page.evaluate("[...document.querySelectorAll('#say div')].map(d => d.textContent)")


def write(page, field, text):
    page.locator(".p0 .f").nth(field).click()
    page.keyboard.press("Control+A")
    page.keyboard.type(text)


# Fields on the first invoice: 0 number, 1 date, 2 item, 3 quantity, 4 price, 5 amount, 6 next item ...
def untouched(page):
    assert len(rows(page)) == 8
    assert "10.00 too high" in notes(page)[1]


def item_named(name):
    def check(page):
        write(page, 2, name)
        assert len(rows(page)) == 8, f"{len(rows(page))} rows instead of 8"
        assert rows(page)[0][3] == name
        assert "everything adds up" in notes(page)[0], notes(page)[0]
    return check


def wrong_quantity(page):
    write(page, 3, "15")
    assert "217.50" in rows(page)[0][7]


def impossible_date(page):
    write(page, 1, "31/02/2027")
    assert rows(page)[0][2] == ""
    assert "date can't be read" in notes(page)[0]


def smudged_amount(page):
    page.locator("#smudge").click()
    page.locator(".p0 .f").nth(5).click()
    assert rows(page)[0][6] == ""
    assert "Can't read the amount" in rows(page)[0][7]


CHECKS = {
    "untouched invoices": untouched,
    "item called Netting 2 m": item_named("Netting 2 m"),
    "item called Total care kit": item_named("Total care kit"),
    "item called Vat cleaner": item_named("Vat cleaner"),
    "wrong quantity": wrong_quantity,
    "impossible date": impossible_date,
    "smudged amount": smudged_amount,
}

failed = 0
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (1440, 390):
        for name, check in CHECKS.items():
            page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
            page.goto(PAGE)
            page.wait_for_selector("#rows tr")
            try:
                check(page)
                print(f"OK    {width} px  {name}")
            except AssertionError as error:
                failed += 1
                print(f"FAIL  {width} px  {name}: {error}")
            page.close()
    browser.close()
print("All passed" if not failed else f"{failed} failed")
sys.exit(bool(failed))
