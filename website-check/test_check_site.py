"""Checks made-up websites kept in memory. Nothing is downloaded.

Run:  python website-check/test_check_site.py
"""
import unittest

import check_site

PHONE = '<meta name="viewport" content="width=device-width">'


def run(start, pages, moved={}):
    """pages is {address: html}, moved is {address: new address}. Returns the pages read and the problems found."""
    def fetch(url, tries=2):
        final = moved.get(url, url)
        return (200, "text/html", PHONE + pages[final], final) if final in pages else (404, "", "", url)

    check_site.fetch, check_site.time.sleep = fetch, lambda seconds: None
    read, faults = check_site.check(start)
    return read, [(fault["title"], fault["proof"]) for fault in faults]


class WebsiteCheck(unittest.TestCase):
    def test_broken_link_is_found(self):
        _, faults = run("https://shop.test/", {"https://shop.test/": '<a href="gone">x</a>'})
        self.assertEqual(faults, [("A link leads to an error page", "https://shop.test/gone")])

    def test_links_that_start_with_www_are_followed(self):
        home, about = "https://www.shop.test/", "https://www.shop.test/about"
        read, _ = run("https://shop.test/", {home: f'<a href="{about}">x</a>', about: "Hello"}, {"https://shop.test/": home})
        self.assertEqual(len(read), 2)

    def test_links_on_a_moved_page(self):
        pages = {"https://shop.test/": '<a href="bikes">x</a>', "https://shop.test/bikes/": '<a href="red">x</a>', "https://shop.test/bikes/red": "Hello"}
        read, faults = run("https://shop.test/", pages, {"https://shop.test/bikes": "https://shop.test/bikes/"})
        self.assertEqual(faults, [])
        self.assertEqual(len(read), 3)


if __name__ == "__main__":
    unittest.main()
