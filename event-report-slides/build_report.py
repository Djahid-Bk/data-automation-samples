"""Turns dashboard exports (CSV) into a slide report (PDF). All data is made up.
Usage: pip install playwright && playwright install chromium && python build_report.py"""
import csv, html, pathlib
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).parent

def rows(name):
    with open(HERE / "data" / name, encoding="utf-8") as f:
        return [{k: int(v) if v.isdigit() else v for k, v in r.items()} for r in csv.DictReader(f)]

def change(new, old):
    return (new - old) / old * 100

def pct(x):
    return f"{'+' if x >= 0 else '−'}{abs(x):.1f}%"

V, T, S, Q = rows("visits.csv"), rows("tickets.csv"), rows("sessions.csv"), rows("survey.csv")
CARDS = {r["card"]: r["value"] for r in rows("dashboard_cards.csv")}
v25, v26 = sum(r["visits_2025"] for r in V), sum(r["visits_2026"] for r in V)
t25, t26 = sum(r["sold_2025"] for r in T), sum(r["sold_2026"] for r in T)
CHECKS = [("Total visits", "visits.csv", v26, CARDS["Total visits"]), ("Tickets sold", "tickets.csv", t26, CARDS["Tickets sold"])]

def n(x):
    return f"{x:,}"

def slide(title, body, source, page):
    return f'<section><h2>{html.escape(title)}</h2><div class="body">{body}</div><footer><span>Source: {html.escape(source)}</span><span>{page}</span></footer></section>'

def visits():
    top = max(max(r["visits_2025"], r["visits_2026"]) for r in V); out = ""
    for r in V:
        def bar(year):
            x = r[f"visits_{year}"]; h = x / top * 330
            return f'<div class="bar"><b>{n(x)}</b><i class="y{year}" style="height:{h:.1f}px;background-size:100% {330 / top * 1000:.2f}px"></i></div>'
        out += f'<div class="day"><div class="pair">{bar(2025)}{bar(2026)}</div><strong>{r["day"]}</strong><span>{pct(change(r["visits_2026"], r["visits_2025"]))}</span></div>'
    return f'<div class="days">{out}</div><p class="key"><i class="y2025"></i>2025 <i class="y2026"></i>2026. Each line in a bar marks 1,000 visits.</p>'

def tickets():
    top = max(max(r["sold_2025"], r["sold_2026"]) for r in T)
    return '<table class="bars">' + "".join(f'<tr><th>{r["ticket"]}</th><td><div><i class="y2025" style="width:{r["sold_2025"] / top * 600:.0f}px"></i><em>{n(r["sold_2025"])}</em></div><div><i class="y2026" style="width:{r["sold_2026"] / top * 600:.0f}px"></i><b>{n(r["sold_2026"])}</b></div></td><td class="num">{pct(change(r["sold_2026"], r["sold_2025"]))}</td></tr>' for r in T) + '</table><p class="key"><i class="y2025"></i>2025 <i class="y2026"></i>2026</p>'

def sessions():
    data = sorted(S, key=lambda r: r["attended"] / r["seats"], reverse=True)
    return '<table class="bars">' + "".join(f'<tr><th>{r["session"]}</th><td><div class="track"><i class="y2026" style="width:{r["attended"] / r["seats"] * 100:.1f}%"></i></div></td><td class="num">{r["attended"] * 100 // r["seats"]}%</td><td class="small">{n(r["attended"])} of {n(r["seats"])} seats</td></tr>' for r in data) + "</table>"

def survey():
    return '<table class="plain"><tr><th>People who agreed</th><td>2025</td><td>2026</td><td>Change</td></tr>' + "".join(f'<tr class="{"low" if r["positive_2026"] < r["positive_2025"] else ""}"><th>{r["question"]}</th><td>{r["positive_2025"]}%</td><td><b>{r["positive_2026"]}%</b></td><td>{r["positive_2026"] - r["positive_2025"]:+d} points</td></tr>'.replace("-", "−") for r in Q) + "</table>"

def checks():
    out = "".join(f'<tr class="{"" if a == b else "low"}"><th>{name}</th><td>{src}</td><td>{n(a)}</td><td>{n(b)}</td><td>{"Match" if a == b else "Please check"}</td></tr>' for name, src, a, b in CHECKS)
    return f'<table class="plain"><tr><th>Number</th><td>Export</td><td>Sum of rows</td><td>Dashboard card</td><td>Result</td></tr>{out}</table><p class="note">The visits card shows {n(CARDS["Total visits"])}, but the four days add up to {n(v26)}. This report uses the sum of the days. Someone should confirm which one is right before it is shared.</p>'

best, worst = max(V, key=lambda r: change(r["visits_2026"], r["visits_2025"])), min(V, key=lambda r: change(r["visits_2026"], r["visits_2025"]))
tb = max(T, key=lambda r: change(r["sold_2026"], r["sold_2025"])); low = min(S, key=lambda r: r["attended"] / r["seats"]); drop = min(Q, key=lambda r: r["positive_2026"] - r["positive_2025"])
cover = f'''<section class="cover"><div><h1>Harbour Pages Book Festival</h1><p>Year-end report 2026</p></div>
<dl><div><dd>{n(v26)}</dd><dt>visits, {pct(change(v26, v25))} on 2025</dt></div><div><dd>{n(t26)}</dd><dt>tickets sold, {pct(change(t26, t25))} on 2025</dt></div><div><dd>{n(CARDS["Survey answers"])}</dd><dt>survey answers</dt></div></dl>
<div class="shelf">{"".join(f'<i style="height:{h}px;width:{w}px;background:{c}"></i>' for h, w, c in [(250,44,"#f0b429"),(300,58,"#2f7f86"),(220,36,"#e9e4d4"),(280,50,"#d9573f"),(330,40,"#f0b429"),(240,62,"#7fb7b2"),(290,38,"#e9e4d4"),(260,54,"#2f7f86"),(310,42,"#d9573f")])}</div><small>Sample report. The festival and all numbers are made up.</small></section>'''
pages = [cover,
    slide(f'{best["day"]} grew most, while {worst["day"]} dipped', visits(), "visits.csv", 2),
    slide(f'{tb["ticket"]} tickets rose {change(tb["sold_2026"], tb["sold_2025"]):.0f}%', tickets(), "tickets.csv", 3),
    slide(f'{low["session"]} filled under half its seats', sessions(), "sessions.csv", 4),
    slide("Queues and finding the way got lower scores", survey(), f'survey.csv, {n(CARDS["Survey answers"])} answers', 5),
    slide("One dashboard number needs a second look", checks(), "dashboard_cards.csv against the exports", 6)]
assert low["attended"] / low["seats"] < .5 and "Queues" in drop["question"]
CSS = '''@page{size:1280px 720px;margin:0}*{box-sizing:border-box;margin:0}body{font-family:"Segoe UI",Arial,sans-serif;color:#15333d;-webkit-print-color-adjust:exact}
section{width:1280px;height:720px;padding:56px 72px 40px;display:flex;flex-direction:column;page-break-after:always;background:#fff;position:relative;overflow:hidden}section:last-child{page-break-after:auto}
h1,h2{font-family:Georgia,serif;font-weight:700;line-height:1.1}h1{font-size:72px;max-width:640px}h2{font-size:42px}.body{flex:1;display:flex;flex-direction:column;justify-content:center}
footer{display:flex;justify-content:space-between;font-size:16px;color:#55707a}.cover{background:#15333d;color:#fff;justify-content:space-between}.cover p{font-size:30px;margin-top:18px}.cover dl{display:grid;gap:18px}.cover dl div{display:flex;align-items:baseline;gap:18px}.cover dd{font:700 46px Georgia,serif;width:160px}.cover dt{font-size:22px}.cover small{font-size:16px;color:#c3d3d6}
.shelf{position:absolute;right:72px;bottom:0;display:flex;align-items:flex-end;gap:5px}.shelf i{display:block;border-radius:4px 4px 0 0}
.y2025{background-color:#a9c3c4}.y2026{background-color:#1f6f78}.days{display:flex;justify-content:space-between}.day{text-align:center;font-size:22px;width:250px}.pair{display:flex;gap:10px;justify-content:center;align-items:flex-end;height:375px;border-bottom:3px solid #15333d;margin-bottom:10px}.day span{display:block;font-size:20px}.bar{width:92px;font-size:20px}.bar i{display:block;margin-top:6px;background-image:linear-gradient(to top,transparent calc(100% - 2px),#fff 0);background-position:bottom}
.key{font-size:18px;margin-top:20px}.key i{display:inline-block;width:18px;height:18px;vertical-align:-3px;margin:0 4px 0 10px}.key i:first-child{margin-left:0}table{border-collapse:collapse;width:100%;font-size:24px}th{text-align:left;font-weight:600}.bars td,.bars th{padding:12px 0}.bars div{display:flex;align-items:center;gap:12px;margin:3px 0}.bars i{display:block;height:26px}.bars em{font-style:normal}.num{text-align:right;font-weight:700}.small{text-align:right;font-size:20px;width:230px}.track{background:#e6eeee;width:520px}
.plain td,.plain th{padding:20px 14px;border-bottom:1px solid #c9d6d8}.plain tr:first-child{font-size:20px;color:#55707a}.plain .low{background:#fff1cc}.note{font-size:24px;line-height:1.45;margin-top:32px;max-width:960px}'''
doc = f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Year-end report (sample)</title><style>{CSS}</style>{"".join(pages)}</html>'
if __name__ == "__main__":
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1280, "height": 720}); pg.set_content(doc)
        pg.pdf(path=str(HERE / "festival_report_sample.pdf"), width="1280px", height="720px", print_background=True)
        over = pg.evaluate("[...document.querySelectorAll('section')].map(s=>s.scrollHeight>720||s.scrollWidth>1280)")
        import sys
        if len(sys.argv) > 1: pg.screenshot(path=sys.argv[1], full_page=True)
        b.close()
    print("6 slides | too tall or wide:", over); print("checks:", [(c[0], c[2] == c[3]) for c in CHECKS])
