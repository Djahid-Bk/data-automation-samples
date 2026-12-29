"""Sends test leads to the running demo and checks every answer."""
import json, sys, urllib.error, urllib.request
URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5678/webhook/new-lead"
T = [
 ("Clear job", {"name": "Sam Reed", "phone": "+44 7700 900111", "service": "Boiler repair", "message": "Can I get a quote?"}, "book", "Which time suits you"),
 ("Missed call", {"phone": "+44 7700 900112", "source": "missed_call"}, "ask", "sorry we missed your call"),
 ("Unclear message", {"name": "Ana", "email": "ana@example.com", "message": "Hello, are you there?"}, "ask", "What do you need help with"),
 ("Burst pipe", {"name": "Lee", "phone": "07700900113", "message": "Burst pipe in the kitchen!"}, "urgent", "turn off the main valve"),
 ("Gas smell", {"name": "Jo", "phone": "07700900114", "message": "I smell gas"}, "urgent", "leave the building"),
 ("Same person again", {"name": "Sam", "phone": "07700 900111", "message": "Need a price please"}, "duplicate", ""),
 ("Same person, now urgent", {"name": "Sam", "phone": "07700 900111", "message": "Now it is a flood"}, "urgent", "alerting a person"),
 ("Asked to stop", {"phone": "07700900115", "message": "Please stop messaging me"}, "stop", ""),
 ("Stopped, writes again", {"phone": "07700900115", "message": "What is the price?"}, "stop", ""),
 ("No contact details", {"name": "X", "email": "not-an-email", "message": "quote"}, "invalid", ""),
 ("Empty form", {}, "invalid", ""),
 ("Code in the name", {"name": "<script>alert(1)</script>", "email": "a@example.com", "message": "price?"}, "book", ""),
]
bad = 0
for name, lead, route, words in T:
    q = urllib.request.Request(URL, json.dumps(lead).encode(), {"Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(q, timeout=30))
    except urllib.error.HTTPError as e:
        sys.exit(f"n8n answered with error {e.code}. Import the workflow and activate it, then run this again.")
    except urllib.error.URLError:
        sys.exit(f"Could not reach n8n at {URL}. Start n8n, import the workflow and activate it, then run this again.")
    ok = r["route"] == route and words in r["reply"] and r["wouldSend"] == bool(r["reply"]) and "<" not in r["reply"] and (len(r["slots"]) == 3) == (route == "book")
    bad += not ok
    print("OK  " if ok else "FAIL", name, "->", r["route"], "|", r["stage"], "|", r["reply"][:110])
print(f"{len(T)-bad} of {len(T)} passed"); sys.exit(bad > 0)
