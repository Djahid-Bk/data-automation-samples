"""Check a small business website for faults that cost it customers.

    python check_site.py https://example.com
    python check_site.py demo            (the made-up shop in demo-site/)

Writes report.html (for the owner) and faults.csv. Reads up to 25 pages of one site, slowly, and never submits a form.
"""
import collections, concurrent.futures, csv, datetime, functools, html, http.server, json, re, sys, threading, time
import urllib.error, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
MAX_PAGES = 25
AGENT = {"User-Agent": "Mozilla/5.0 (compatible; website-check/1.0)"}
RAW_FORM = re.compile(r"\[(?:contact-form-7|gravityforms?|wpforms|ninja_forms?|fluentform|formidable)\b[^\]]*\]|contact form not found", re.I)
OLD_NOTICE = re.compile(r"[^.!?\n]*\b(?:christmas|easter|bank holiday|new year|holiday)\b[^.!?\n]*\b(20\d\d)\b[^.!?\n]*[.!?]?", re.I)
PHONE = re.compile(r"(?<!\d)(?:\+44 ?|0)\d[\d ]{7,12}\d(?!\d)")
RANK = {"Fix first": 0, "Fix soon": 1, "Tidy up": 2}


def fetch(url, tries=2):
    """Return (status, content type, text, final address). Status 0 means no answer."""
    for left in range(tries, 0, -1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=12) as r:
                kind = r.headers.get("Content-Type", "")
                body = r.read(1_500_000).decode(r.headers.get_content_charset() or "utf-8", "ignore") if "html" in kind else ""
                return r.status, kind, body, r.geturl()
        except urllib.error.HTTPError as e:
            return e.code, "", "", url
        except Exception:
            if left > 1:
                time.sleep(1)
    return 0, "", "", url


def visible(page):
    page = re.sub(r"(?is)<(script|style|noscript|template|textarea|pre|code)\b.*?</\1>|<!--.*?-->", " ", page)
    page = re.sub(r"(?i)</?(?:p|div|h[1-6]|li|ul|nav|br|tr|td|section|header|footer|title|body)\b[^>]*>", "\n", page)
    text = html.unescape(re.sub(r"<[^>]+>", " ", page))
    return "\n".join(line for line in (re.sub(r"\s+", " ", x).strip() for x in text.split("\n")) if line)


@functools.lru_cache(maxsize=None)
def domain_missing(domain):
    """True only when public DNS clearly says the domain does not exist."""
    if domain.endswith((".invalid", ".example")):
        return domain.endswith(".invalid")
    try:
        q = urllib.request.urlopen(f"https://dns.google/resolve?name={urllib.parse.quote(domain)}&type=MX", timeout=10)
        return json.load(q)["Status"] == 3
    except Exception:
        return False


def plain(url):
    """The address without "www.", because example.com and www.example.com are one website."""
    return url.replace("://www.", "://", 1)


def check(start):
    host = urllib.parse.urlparse(plain(start)).netloc
    queue, seen, pages, links, faults = collections.deque([start]), {plain(start)}, {}, collections.defaultdict(set), []

    def add(rank, title, page, proof, fix):
        for f in faults:
            if f["title"] == title and f["proof"] == proof:
                f["pages"].add(page)
                return
        faults.append(dict(rank=rank, title=title, pages={page}, proof=proof, fix=fix))

    while queue and len(pages) < MAX_PAGES:
        url = queue.popleft()
        status, kind, body, final = fetch(url)
        if url == start and not body:
            sys.exit(f"Could not read {start} (answer {status}). Nothing was checked.")
        if not body or urllib.parse.urlparse(plain(final)).netloc != host:
            continue
        pages[url] = body
        seen.add(plain(final))
        markup = re.sub(r"(?is)<(script|style|template)\b.*?</\1>|<!--.*?-->", " ", body)
        for tag, value in re.findall(r'<(?:a|img)\b[^>]*?\b(href|src)=["\']([^"\']+)["\']', markup, re.I):
            value = html.unescape(value).strip()
            if value.lower().startswith("mailto:"):
                address = urllib.parse.unquote(value[7:].split("?")[0]).strip()
                if "@" in address and domain_missing(address.split("@")[-1].lower()):
                    add("Fix first", "Emails to this address never arrive", url, address,
                        "Correct the spelling of the address in the link, then send yourself a test email from it.")
                continue
            if value.startswith(("#", "tel:", "javascript:", "data:", "sms:", "whatsapp:")):
                continue
            target = urllib.parse.urldefrag(urllib.parse.urljoin(final, value))[0]
            if not target.startswith("http"):
                continue
            links[target].add((url, tag.lower()))
            inside = urllib.parse.urlparse(plain(target)).netloc == host
            if tag.lower() == "href" and inside and plain(target) not in seen and not re.search(r"\.(pdf|jpe?g|png|webp|zip|docx?)$", target, re.I):
                seen.add(plain(target))
                queue.append(target)
        time.sleep(0 if host.startswith("127.") else 0.3)

    phones = collections.defaultdict(set)
    this_year = datetime.date.today().year
    for url, body in pages.items():
        text = visible(body)
        if m := RAW_FORM.search(text):
            add("Fix first", "Customers can't send this form", url, m.group(0),
                "Put a working form back on the page and check that a test enquiry reaches your inbox.")
        if not re.search(r'<meta[^>]+name=["\']?viewport', body, re.I):
            add("Fix soon", "This page is tiny on a phone", url, "No phone layout set",
                "Give the page a phone layout so people can read it without zooming.")
        if m := OLD_NOTICE.search(text):
            if int(m.group(1)) < this_year:
                add("Fix soon", "An old notice is still showing", url, m.group(0).strip()[-160:],
                    "Remove the notice, or replace it with this year's dates.")
        for n in PHONE.findall(text):
            phones[re.sub(r"\D", "", n).removeprefix("44").lstrip("0")].add((n.strip(), url))
    if len(phones) > 1:
        common = max(phones, key=lambda k: len({u for _, u in phones[k]}))
        for key, found in phones.items():
            if key != common and len({u for _, u in found}) < len({u for _, u in phones[common]}):
                usual = next(iter(phones[common]))[0]
                for number, url in found:
                    add("Fix soon", "The phone number here is different", url, f"{number} (other pages say {usual})",
                        "Check which number is right. Ignore this if the page is about another branch.")

    todo = [t for t in links if t not in pages][:200]
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        answers = list(pool.map(lambda t: fetch(t, 1)[0], todo))
    for target, status in zip(todo, answers):
        if status in (404, 410):
            places = sorted(links[target])
            for url, tag in places:
                if tag == "src":
                    add("Tidy up", "A picture is missing", url, target, "Upload the picture again, or remove it.")
                else:
                    add("Fix soon", "A link leads to an error page", url, target, "Point the link to the right page, or remove it.")
    faults.sort(key=lambda f: (RANK[f["rank"]], -len(f["pages"])))
    return pages, faults


def report(site, pages, faults, shown):
    short = lambda u: html.escape(urllib.parse.urlparse(u).path.strip("/") or "the homepage")
    first = sum(f["rank"] == "Fix first" for f in faults)
    lead = (f"{first} of them stop customers from reaching you. Start there." if first > 1 else
            "One of them stops customers from reaching you. Start there." if first else "None of them stop customers from reaching you.")
    n = len(faults)
    title = f"{n} thing{'s' * (n != 1)} to fix" if n else "Nothing to fix"
    rows = ""
    for rank in RANK:
        group = [f for f in faults if f["rank"] == rank]
        if not group:
            continue
        rows += f'<section class="{rank.split()[1] if rank != "Tidy up" else "tidy"}"><h2>{rank}</h2><div>'
        for f in group:
            where = ", ".join(f"<b>{short(u)}</b>" for u in sorted(f["pages"]))
            proof = f["proof"].replace(site.rstrip("/"), "")
            rows += (f'<article><h3>{html.escape(f["title"])}</h3><p class="where">On {where}</p>'
                     f'<p class="proof"><mark>{html.escape(proof)}</mark></p><p>{html.escape(f["fix"])}</p></article>')
        rows += "</div></section>"
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Website check: {html.escape(shown)}</title>
<link href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;600;800&display=swap" rel="stylesheet">
<style>*{{box-sizing:border-box;margin:0}}body{{font:400 17px/1.5 "Schibsted Grotesk",system-ui,sans-serif;color:#1c2540;background:#fff}}
main{{max-width:980px;margin:auto;padding:56px 32px 72px}}header{{padding-bottom:40px}}h1{{font-weight:800;font-size:clamp(44px,9vw,84px);line-height:.98;letter-spacing:-.035em;margin:18px 0 16px}}
.lead{{font-size:21px;font-weight:600}}section{{display:grid;grid-template-columns:200px 1fr;gap:32px;border-top:3px solid #1c2540;padding:26px 0 14px}}
h2{{font-size:24px;font-weight:800;line-height:1.1}}article{{padding-bottom:26px}}article+article{{border-top:1px solid #cfd5e4;padding-top:22px}}h3{{font-size:21px;font-weight:800;line-height:1.25}}
.where{{color:#55607e}}.where b{{font-weight:600}}.proof{{margin:10px 0}}mark{{background:#ffe45c;color:inherit;padding:3px 6px;font-weight:600;overflow-wrap:anywhere;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.first{{border-color:#d3222a}}.first h2{{color:#c01820}}footer{{border-top:1px solid #cfd5e4;padding-top:20px;color:#55607e;font-size:15px}}
@media(max-width:640px){{main{{padding:32px 20px}}section{{grid-template-columns:1fr;gap:14px}}}}@media print{{main{{padding:0}}article{{break-inside:avoid}}}}</style>
<main><header><p>Website check for <b>{html.escape(shown)}</b>, {datetime.date.today():%d %B %Y}</p><h1>{title}</h1>
<p class="lead">{lead}</p></header>{rows}<footer><p>{len(pages)} pages were read. No forms were sent and nothing on the website was changed. A check like this can miss things that only show after logging in or paying.</p></footer></main></html>"""


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    site, shown, server = sys.argv[1], None, None
    if site == "demo":
        quiet = type("Quiet", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None})
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(quiet, directory=str(HERE / "demo-site")))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        site, shown = f"http://127.0.0.1:{server.server_port}/", "Fernhill Cycles (a made-up shop)"
    elif not site.startswith("http"):
        site = "https://" + site
    pages, faults = check(site)
    (HERE / "report.html").write_text(report(site, pages, faults, shown or urllib.parse.urlparse(site).netloc), encoding="utf-8")
    with open(HERE / "faults.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Priority", "Problem", "Pages", "What we saw", "How to fix it"])
        w.writerows([x["rank"], x["title"], ", ".join(sorted(urllib.parse.urlparse(u).path or "/" for u in x["pages"])), x["proof"].replace(site.rstrip("/"), ""), x["fix"]] for x in faults)
    print(f"{len(pages)} pages read, {len(faults)} faults found. See report.html")
    if server:
        server.shutdown()


if __name__ == "__main__":
    main()
