"""Plays two made-up clinic days against the running demo and checks every answer."""
import json, random, sys, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5678/webhook/appointments"
# A random far-off week and random phone numbers, so the tests can run again without clashing.
DAY = datetime(2040, 1, 1, tzinfo=timezone.utc) + timedelta(days=random.randrange(3000))
run = f"{random.randrange(10**5):05d}"
P = {n: f"07{i}{i}0{run}" for i, n in enumerate(["Maya", "Tom", "Ana", "Ben", "Zoe", "Lee"], 1)}
at = lambda day, hour, minute=0: (DAY + timedelta(days=day, hours=hour, minutes=minute)).isoformat()
def send(event, now, **data):
    q = urllib.request.Request(URL, json.dumps({"event": event, "now": now, **data}).encode(), {"Content-Type": "application/json"})
    try: return json.load(urllib.request.urlopen(q, timeout=30))
    except urllib.error.HTTPError as e: sys.exit(f"n8n answered with error {e.code}. Import the workflow and activate it, then run this again.")
    except urllib.error.URLError: sys.exit(f"Could not reach n8n at {URL}. Start n8n, import the workflow and activate it, then run this again.")
results = []
def check(name, r, result, texts=(), staff=()):
    got = [(m["to"], m["text"]) for m in r["messages"]]
    ok = r["result"].startswith(result) and len(got) == len(texts) and all(any(t == P[w] and words in x for t, x in got) for w, words in texts) \
        and len(r["staff"]) == len(staff) and all(any(s in x for x in r["staff"]) for s in staff) and r["reallySent"] is False
    results.append(ok); print("OK  " if ok else "FAIL", name, "->", r["result"], "" if ok else json.dumps(r)[:600])
book = lambda who, hour, now=at(0, 9): send("booking", now, name=who + " Example", phone=P[who], start=at(3, hour))
check("Book Maya", book("Maya", 11), "booked", [("Maya", "We will remind you")])
check("Book Tom", book("Tom", 10), "booked", [("Tom", "booked for")])
check("Book Ana", book("Ana", 12), "booked", [("Ana", "booked for")])
check("Same time twice", book("Lee", 11), "refused: that time is taken")
check("Time already past", send("booking", at(4, 9), name="Lee", phone=P["Lee"], start=at(3, 15)), "refused: the time")
check("Bad phone", send("booking", at(0, 9), name="Lee", phone="12", start=at(3, 15)), "refused: no working")
check("Waiting list: Ben", send("waiting", at(0, 9), name="Ben Example", phone=P["Ben"]), "added")
check("Waiting list: Zoe", send("waiting", at(0, 9), name="Zoe Example", phone=P["Zoe"]), "added")
check("Ben twice", send("waiting", at(0, 9), name="Ben Example", phone=P["Ben"]), "already")
check("Two days before: quiet", send("check", at(1, 9)), "checked")
check("Day before, 10:00", send("check", at(2, 10)), "checked", [("Tom", "Reply YES")])
check("Same check again", send("check", at(2, 10)), "checked")
check("Day before, 12:00", send("check", at(2, 12)), "checked", [("Maya", "Reply YES"), ("Ana", "Reply YES")])
check("Tom says yes", send("reply", at(2, 12, 5), phone=P["Tom"], text="Yes!"), "confirmed", [("Tom", "confirmed")])
check("Unclear reply", send("reply", at(2, 12, 6), phone=P["Ana"], text="No problem, can I bring my son?"), "passed to a person", [], ["bring my son"])
check("Maya cancels", send("reply", at(2, 12, 10), phone=P["Maya"], text="NO"), "cancelled", [("Maya", "cancelled"), ("Ben", "opened up")])
check("Ben is too slow", send("check", at(2, 13, 15)), "checked", [("Zoe", "opened up")])
check("Ben answers late", send("reply", at(2, 13, 20), phone=P["Ben"], text="yes"), "passed to a person", [], ["yes"])
check("Zoe takes it", send("reply", at(2, 13, 25), phone=P["Zoe"], text="yes"), "place filled", [("Zoe", "It's yours")])
check("Tom: 2 hours before", send("check", at(3, 8)), "checked", [("Tom", "See you soon")])
r = send("check", at(3, 9, 45)); check("Zoe: 2 hours before", r, "checked", [("Zoe", "See you soon")])
r = send("check", at(3, 10)); check("Ana never answered", r, "checked", [], ["Call Ana"])
check("Ana says stop", send("reply", at(3, 10, 5), phone=P["Ana"], text="STOP"), "no more texts", [], ["no more texts"])
check("Ana gets no text", send("booking", at(3, 10, 6), name="Ana Example", phone=P["Ana"], start=at(9, 9)), "booked")
check("Unknown event", send("party", at(3, 11)), "refused: unknown")
r = send("check", at(20, 9)); results.append(r["diary"] == []); print("OK  " if results[-1] else "FAIL", "Old visits are cleared")
print(f"{sum(results)} of {len(results)} passed"); sys.exit(not all(results))
