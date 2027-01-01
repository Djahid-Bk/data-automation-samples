"""Opens the page in a browser, loads small files and checks the cleaned rows.

Needs Playwright:  pip install playwright  and  playwright install chromium
Run:  python spreadsheet-cleaner/test_page.py
"""
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGE = (Path(__file__).parent / "index.html").resolve().as_uri()


class SpreadsheetCleaner(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.player = sync_playwright().start()
        cls.browser = cls.player.chromium.launch()
        cls.page = cls.browser.new_page()
        cls.page.goto(PAGE, wait_until="domcontentloaded")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.player.stop()

    def clean(self, *lines):
        """Returns the cleaned file as lines, and how many cells need a person to look."""
        return self.page.evaluate("text => { FS.load(text, 'test'); return [FS.csv().trim().split('\\r\\n'), FS.last.look] }", "\n".join(lines))

    def test_prices_become_plain_numbers(self):
        lines, look = self.clean("Item,Price", 'Lamp,"£1,240.50"', 'Desk,"1.105,00 £"', "Chair,£89")
        self.assertEqual(lines[1:], ["Lamp,1240.50", "Desk,1105.00", "Chair,89.00"])
        self.assertEqual(look, 0)

    def test_unclear_price_is_not_guessed(self):
        lines, look = self.clean("Item,Price", "Lamp,£12.50", "Desk,£1.250", "Chair,£89.00")
        self.assertEqual(lines[2], "Desk,£1.250")
        self.assertEqual(look, 1)

    def test_extra_cell_far_down_is_kept(self):
        lines, _ = self.clean("Item,Note", *[f"Lamp {n},ok" for n in range(600)], "Desk,ok,call back")
        self.assertEqual(lines[-1], "Desk,ok,call back")

    def test_repeated_row_is_removed(self):
        self.assertEqual(len(self.clean("Item,Note", "Lamp,ok", " lamp ,OK")[0]), 2)


if __name__ == "__main__":
    unittest.main()
