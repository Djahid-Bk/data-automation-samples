"""Writes lead-follow-up.workflow.json, ready to import into n8n."""
import json, os
QUALIFY = r"""
// Reads one lead, checks it, scores it and writes the first reply.
const b = $json.body || {};
const clean = (v, n) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);
const lead = {
  name: clean(b.name, 60), phone: clean(b.phone, 30).replace(/[^\d+]/g, ''), email: clean(b.email, 100).toLowerCase(),
  service: clean(b.service, 80), message: clean(b.message, 500), source: b.source === 'missed_call' ? 'missed_call' : 'form',
};
const emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(lead.email), phoneOk = /^\+?\d{8,15}$/.test(lead.phone);
const text = (lead.service + ' ' + lead.message).toLowerCase();
const has = (...w) => w.some(x => text.includes(x));
const store = $getWorkflowStaticData('global');
store.seen = store.seen || {}; store.stopped = store.stopped || {};
const now = Date.now(), key = phoneOk ? lead.phone.replace(/\D/g, '').slice(-9) : lead.email;
for (const k in store.seen) if (now - store.seen[k] > 864e5) delete store.seen[k];
let route, reason;
if (!emailOk && !phoneOk) { route = 'invalid'; reason = 'No working phone number or email'; }
else if (has('smell gas', 'gas leak', 'smell of gas')) { route = 'urgent'; reason = 'Possible gas leak'; }
else if (has('burst', 'flood', 'no heating', 'no hot water', 'water everywhere')) { route = 'urgent'; reason = 'Emergency words in the message'; }
else if (has('unsubscribe', 'stop texting', 'stop messaging', "don't contact", 'do not contact')) { route = 'stop'; reason = 'Asked not to be contacted'; store.stopped[key] = now; }
else if (store.stopped[key]) { route = 'stop'; reason = 'Asked earlier not to be contacted'; }
else if (store.seen[key]) { route = 'duplicate'; reason = 'Same person wrote in the last 24 hours'; }
else if (lead.source === 'missed_call' && !lead.message) { route = 'ask'; reason = 'Missed call, need not known yet'; }
else if (has('quote', 'price', 'cost', 'install', 'replace', 'repair', 'fix', 'leak', 'boiler', 'book')) { route = 'book'; reason = 'Clear job request'; }
else { route = 'ask'; reason = 'Not clear what they need'; }
if (['urgent', 'book', 'ask'].includes(route)) store.seen[key] = now;
const hi = lead.name ? `Hi ${lead.name.split(' ')[0]}, ` : 'Hi, ';
const slots = [];
for (let d = new Date($now.toISO()), i = 1; slots.length < 3; i++) {
  const x = new Date(d.getTime() + i * 864e5), wd = x.getUTCDay();
  if (wd !== 0 && wd !== 6) slots.push(x.toISOString().slice(0, 10) + (slots.length % 2 ? ' at 14:00' : ' at 10:00'));
}
const reply = {
  urgent: reason === 'Possible gas leak'
    ? 'Please leave the building now, leave the door open and don\'t use switches or flames. Call your gas emergency number from outside. We are alerting our team too.'
    : hi + 'this sounds urgent. We are alerting a person on our team now. If water is running, turn off the main valve if you can do it safely.',
  book: hi + `thanks for contacting Northfield Plumbing. We can look at this. Which time suits you: ${slots.join(', ')}? Nothing is booked until we confirm it.`,
  ask: hi + (lead.source === 'missed_call' ? 'sorry we missed your call. ' : 'thanks for your message. ') + 'What do you need help with, and what is your postcode?',
}[route] || '';
return [{ json: { ...lead, route, reason, reply, slots: route === 'book' ? slots : [], channel: phoneOk ? 'text' : 'email', receivedAt: $now.toISO() } }];
"""
STAGE = lambda s: "const d = $json;\nreturn [{ json: { ...d, stage: %s } }];" % json.dumps(s)
nodes, links = [], {}
def node(name, typ, ver, x, y, params, **kw):
    nodes.append({"id": f"n{len(nodes)+1}", "name": name, "type": "n8n-nodes-base."+typ, "typeVersion": ver, "position": [x, y], "parameters": params, **kw})
def link(a, b, out=0):
    m = links.setdefault(a, {"main": []})["main"]
    while len(m) <= out: m.append([])
    m[out].append({"node": b, "type": "main", "index": 0})
node("New lead", "webhook", 2, 0, 300, {"httpMethod": "POST", "path": "new-lead", "responseMode": "responseNode", "options": {}}, webhookId="new-lead-demo")
node("Check and qualify", "code", 2, 240, 300, {"jsCode": QUALIFY.strip()})
routes = ["urgent", "book", "ask", "other"]
def rule(r):
    if r == "other": cond = {"leftValue": "={{ $json.reply }}", "rightValue": "", "operator": {"type": "string", "operation": "empty", "singleValue": True}}
    else: cond = {"leftValue": "={{ $json.route }}", "rightValue": r, "operator": {"type": "string", "operation": "equals"}}
    return {"conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict", "version": 2}, "conditions": [{"id": "c-"+r, **cond}], "combinator": "and"}, "renameOutput": True, "outputKey": r}
node("Where should it go?", "switch", 3.2, 480, 300, {"rules": {"values": [rule(r) for r in routes]}, "options": {}})
for i, (n, s) in enumerate([("Alert a person", "Person alerted"), ("Offer booking times", "Waiting for a time"), ("Ask one question", "Waiting for details"), ("Log only, no reply", "No reply sent")]):
    node(n, "code", 2, 760, i*180, {"jsCode": STAGE(s)}); link("Where should it go?", n, i); link(n, "Send the reply (demo)")
node("Send the reply (demo)", "code", 2, 1020, 300, {"jsCode": "// Demo: nothing leaves this computer. For a client, replace this node with their\n// text message or email node and use {{ $json.reply }}.\nconst d = $json;\nreturn [{ json: { ...d, wouldSend: !!d.reply } }];"})
node("Answer the website", "respondToWebhook", 1.1, 1260, 300, {"respondWith": "json", "responseBody": "={{ JSON.stringify($json) }}", "options": {}})
node("Note", "stickyNote", 1, 180, -40, {"content": "## Lead follow-up demo\nMade-up plumbing company. A missed call or form lead comes in, gets checked, sorted and answered. Emergencies go to a person first.", "width": 420, "height": 180})
link("New lead", "Check and qualify"); link("Check and qualify", "Where should it go?"); link("Send the reply (demo)", "Answer the website")
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lead-follow-up.workflow.json")
json.dump({"id": "leadFollowUpDemo", "name": "Lead follow-up (demo)", "nodes": nodes, "connections": links, "settings": {"executionOrder": "v1"}, "active": False}, open(out, "w", encoding="utf-8"), indent=2)
print("saved", len(nodes), "nodes")
