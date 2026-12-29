# Broken link finder

![Broken link finder](../images/broken-link-finder.png)

Reads the pages of a website and checks every link, image, script and stylesheet. For each problem it gives the page it is on, the link's text and how many pages have it. Links that only refuse automatic checks are kept apart. The example comes from a test website with known problems.

It follows the website's robots.txt. Links added later by JavaScript are not seen.

This folder shows an example result: `example_report.csv`. The code isn't included.
