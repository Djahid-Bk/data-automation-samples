"""Opens the page at computer and phone size and checks the reading rules.
Needs Playwright: pip install playwright, then playwright install chromium."""
import pathlib
import sys
from playwright.sync_api import sync_playwright

PAGE = pathlib.Path(__file__).with_name("index.html").resolve().as_uri()
GOOD = {  # text -> hours for each job
    "7 hrs on Oak St today": {214: 7}, "4h 221 and 3.5h harbour gate": {221: 4, 230: 3.5},
    "7 to 3:30 at the school, half hour lunch": {236: 8}, "7-4 oak 30 min lunch": {214: 8.5},
    "8am to 4:30pm oak, 1 hour lunch": {214: 7.5}, "6h30 oak": {214: 6.5}, "6,5h oak": {214: 6.5},
    "4 and a half hours mill": {221: 4.5}, "45 min harbor": {230: .75}, "214 3h, 236 5h": {214: 3, 236: 5},
    "2 hours 30 min school": {236: 2.5}, "8h school minus 30 min lunch": {236: 7.5},
}
ASK = {
    "finished the railings, long day!": "hours", "8h": "job", "9h at the warehouse": "job", "done": "both",
    "about 5h oak": "unsure", "2-3 hours oak": "unsure", "-4h oak": "unsure", "6h oak and school": "split",
    "6h oak, 2h warehouse": "split", "25h oak": "big", "0h oak": "big", "6h 245": "job", "6h oak 245": "job",
}
bad = 0


def check(name, ok):
    global bad
    bad += not ok
    print("OK  " if ok else "FAIL", name)


with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((1360, 900), (390, 844)):
        g = b.new_page(viewport={"width": w, "height": h})
        errors = []
        g.on("pageerror", lambda e: errors.append(str(e)))
        g.goto(PAGE, wait_until="domcontentloaded")
        g.wait_for_timeout(700)
        for t, want in GOOD.items():
            got = g.evaluate("t=>{reset();const k=take('Ken',t);return k||Object.fromEntries(log.map(l=>[l.id,l.h]))}", t)
            check(f"{w}: {t}", got == {str(k): v for k, v in want.items()})
        for t, want in ASK.items():
            got = g.evaluate("t=>{reset();const k=take('Ken',t);return [k,log.length]}", t)
            check(f"{w}: asks about: {t}", got == [want, 0])
        g.evaluate("reset()")
        g.click("#all")
        check(f"{w}: totals after all texts", g.evaluate("JOBS.map(j=>used(j.id))") == [48, 42.5, 25.5, 104])
        check(f"{w}: four questions waiting", g.locator(".q1").count() == 4)
        check(f"{w}: one job over its bid", g.locator(".job.bad").count() == 1)
        g.locator(".q1 input").first.fill("6h")
        g.locator(".q1 input").first.press("Enter")
        check(f"{w}: an answer fills the gap", g.evaluate("used(221)") == 48.5 and g.locator(".q1").count() == 3)
        g.click("[data-drop]")
        check(f"{w}: a repeat can be dropped", g.evaluate("used(230)") == 25.5 and g.locator(".q1").count() == 2)
        g.fill("#txt", "<img src=x onerror=alert(1)> 5h oak")
        g.press("#txt", "Enter")
        check(f"{w}: typed code stays text", g.locator("#bub img").count() == 0)
        check(f"{w}: file has every line", g.evaluate("csv().split('\\r\\n').length===log.length+1"))
        check(f"{w}: no sideways scroll", g.evaluate("document.documentElement.scrollWidth<=innerWidth"))
        check(f"{w}: no errors", not errors)
        if len(sys.argv) > 1:
            g.evaluate("reset();scrollTo(0,0)")
            g.click("#all")
            g.evaluate("scrollTo(0,0)")
            g.wait_for_timeout(1000)
            g.screenshot(path=f"{sys.argv[1]}/jh-{w}.png", full_page=True)
    b.close()
print("All passed" if not bad else f"{bad} failed")
sys.exit(bool(bad))
