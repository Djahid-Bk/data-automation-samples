"""Writes appointment-reminders.workflow.json, ready to import into n8n."""
import json, os

# Small helpers every step shares. The diary lives in the workflow's own memory.
SHARED = r"""
const HOUR = 36e5, memory = $getWorkflowStaticData('global');
const store = JSON.parse(memory.saved || '{"diary":{},"waiting":[],"stopped":{}}');
const b = $json.body || {};
const now = b.now && !isNaN(Date.parse(b.now)) ? Date.parse(b.now) : Date.now(); // "now" lets the tests move the clock
const clean = (v, n) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, n);
const phoneOf = v => { const p = clean(v, 30).replace(/[^\d+]/g, ''); return /^\+?\d{8,15}$/.test(p) ? p : ''; };
const keyOf = p => p.replace(/\D/g, '').slice(-9);
const first = n => n.split(' ')[0];
const when = ms => { const d = new Date(ms); return ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][d.getUTCDay()] + ' at ' + d.toISOString().slice(11, 16); };
const messages = [], staff = [];
const text = (who, words) => { if (!store.stopped[keyOf(who.phone)]) messages.push({ to: who.phone, text: words }); };
const offerNext = slot => {
  const p = store.waiting.find(w => !slot.asked.includes(keyOf(w.phone)) && !store.stopped[keyOf(w.phone)]);
  if (!p) { slot.status = 'free'; slot.offer = null; staff.push(`${when(slot.start)} is free and nobody is left on the waiting list`); return; }
  slot.status = 'offered'; slot.offer = { ...p, until: now + HOUR }; slot.asked.push(keyOf(p.phone));
  text(p, `Hi ${first(p.name)}, a place opened up on ${when(slot.start)}. Reply YES within an hour to take it.`);
};
const done = result => { memory.saved = JSON.stringify(store); return [{ json: { result, messages, staff, diary: Object.values(store.diary).sort((x, y) => x.start - y.start).map(a => ({ time: when(a.start), name: a.status === 'free' || a.status === 'offered' ? '' : a.name, status: a.status })) } }]; };
"""
BOOK = r"""
const name = clean(b.name, 60) || 'there', phone = phoneOf(b.phone), start = Date.parse(b.start || '');
if (!phone) return done('refused: no working phone number');
if (isNaN(start) || start <= now) return done('refused: the time is missing or already past');
const old = store.diary[start];
if (old && old.status !== 'free') return done('refused: that time is taken');
const soon = start - now <= 24 * HOUR;
store.diary[start] = { start, name, phone, status: soon ? 'asked' : 'booked', askedAt: soon ? now : 0, asked: [], offer: null, finalSent: false };
text({ phone }, `Hi ${first(name)}, you are booked for ${when(start)}.` + (soon ? ' Reply YES to confirm or NO to cancel.' : ' We will remind you the day before.'));
return done('booked');
"""
WAIT = r"""
const name = clean(b.name, 60) || 'there', phone = phoneOf(b.phone);
if (!phone) return done('refused: no working phone number');
if (store.waiting.some(w => keyOf(w.phone) === keyOf(phone))) return done('already on the waiting list');
store.waiting.push({ name, phone });
return done('added to the waiting list');
"""
CHECK = r"""
// Runs every 15 minutes. Each message is sent once, however often this runs.
for (const a of Object.values(store.diary)) {
  const left = a.start - now;
  if (left <= 0) { delete store.diary[a.start]; continue; }
  if (a.status === 'offered' && now >= a.offer.until) { offerNext(a); continue; }
  const quiet = store.stopped[keyOf(a.phone)];
  if (a.status === 'booked' && left <= 24 * HOUR) {
    a.status = 'asked'; a.askedAt = now;
    text(a, `Hi ${first(a.name)}, a reminder of your visit on ${when(a.start)}. Reply YES to confirm or NO to cancel.`);
  }
  if (left <= 2 * HOUR && !a.finalSent && ['asked', 'confirmed'].includes(a.status)) {
    a.finalSent = true;
    if (a.status === 'confirmed' && !quiet) text(a, `See you soon, ${first(a.name)}. Your visit is ${when(a.start)}.`);
    if (a.status === 'asked') staff.push(`Call ${a.name} on ${a.phone}: no answer about ${when(a.start)}`);
  }
}
return done('checked');
"""
REPLY = r"""
const phone = phoneOf(b.phone), key = keyOf(phone), said = clean(b.text, 300), word = said.toLowerCase().replace(/[^a-z' ]/g, '').trim();
if (!phone) return done('refused: no working phone number');
const yes = ['yes', 'y', 'ok', 'confirm', 'yes please'].includes(word), no = ['no', 'n', 'cancel', "can't", 'cant'].includes(word);
if (['stop', 'unsubscribe', 'stop texting me'].includes(word)) { store.stopped[key] = now; staff.push(`${phone} asked for no more texts. Their booking is unchanged`); return done('no more texts'); }
const all = Object.values(store.diary);
const offer = all.find(a => a.status === 'offered' && keyOf(a.offer.phone) === key && now < a.offer.until);
if (offer && yes) {
  const p = offer.offer; Object.assign(offer, { name: p.name, phone: p.phone, status: 'confirmed', offer: null, finalSent: false });
  store.waiting = store.waiting.filter(w => keyOf(w.phone) !== key);
  text(p, `It's yours, ${first(p.name)}. See you on ${when(offer.start)}.`); return done('place filled from the waiting list');
}
if (offer && no) { offerNext(offer); return done('offer declined'); }
const mine = all.filter(a => keyOf(a.phone) === key && ['booked', 'asked', 'confirmed'].includes(a.status) && a.start > now).sort((x, y) => y.askedAt - x.askedAt || x.start - y.start)[0];
if (mine && yes) { const again = mine.status === 'confirmed'; mine.status = 'confirmed'; if (!again) text(mine, `Thanks, ${first(mine.name)}. You are confirmed for ${when(mine.start)}.`); return done('confirmed'); }
if (mine && no) { text(mine, `No problem, ${first(mine.name)}. ${when(mine.start)} is cancelled.`); mine.asked = [key]; offerNext(mine); return done('cancelled'); }
staff.push(`Read this reply from ${phone}: "${said}"`);
return done('passed to a person');
"""
nodes, links = [], {}
def node(name, typ, ver, x, y, params, **kw):
    nodes.append({"id": f"n{len(nodes)+1}", "name": name, "type": "n8n-nodes-base." + typ, "typeVersion": ver, "position": [x, y], "parameters": params, **kw})
def link(a, b, out=0):
    m = links.setdefault(a, {"main": []})["main"]
    while len(m) <= out: m.append([])
    m[out].append({"node": b, "type": "main", "index": 0})
def rule(v):
    return {"conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict", "version": 2}, "conditions": [{"id": "c-" + v, "leftValue": "={{ $json.body?.event ?? '' }}", "rightValue": v, "operator": {"type": "string", "operation": "equals"}}], "combinator": "and"}, "renameOutput": True, "outputKey": v}

steps = [("booking", "Save the booking", BOOK), ("waiting", "Add to waiting list", WAIT), ("reply", "Read the reply", REPLY), ("check", "Find who needs a reminder", CHECK)]
node("Something happened", "webhook", 2, 0, 240, {"httpMethod": "POST", "path": "appointments", "responseMode": "responseNode", "options": {}}, webhookId="appointments-demo")
node("What is it?", "switch", 3.2, 240, 240, {"rules": {"values": [rule(s[0]) for s in steps]}, "options": {"fallbackOutput": "extra"}})
link("Something happened", "What is it?")
node("Every 15 minutes", "scheduleTrigger", 1.2, 240, 680, {"rule": {"interval": [{"field": "minutes", "minutesInterval": 15}]}})
for i, (_, name, code) in enumerate(steps):
    node(name, "code", 2, 540, i * 180, {"jsCode": (SHARED + code).strip()}); link("What is it?", name, i); link(name, "Send the texts (demo)")
node("Not understood", "code", 2, 540, 720, {"jsCode": "return [{ json: { result: 'refused: unknown event', messages: [], staff: [], diary: [] } }];"})
link("What is it?", "Not understood", 4); link("Not understood", "Send the texts (demo)"); link("Every 15 minutes", "Find who needs a reminder")
node("Send the texts (demo)", "code", 2, 840, 240, {"jsCode": "// Demo: nothing leaves this computer. For a client, send each item in \"messages\"\n// with their text message service and each item in \"staff\" to their team.\nreturn [{ json: { ...$json, reallySent: false } }];"})
node("Answer the sender", "respondToWebhook", 1.1, 1100, 240, {"respondWith": "json", "responseBody": "={{ JSON.stringify($json) }}", "options": {}})
link("Send the texts (demo)", "Answer the sender")
node("Note", "stickyNote", 1, -20, -60, {"content": "## Appointment reminders demo\nMade-up dental clinic. Reminds people the day before, reads YES or NO, and offers a cancelled place to the waiting list.", "width": 440, "height": 180})
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "appointment-reminders.workflow.json")
json.dump({"id": "visitRemindDemo1", "name": "Appointment reminders (demo)", "nodes": nodes, "connections": links, "settings": {"executionOrder": "v1"}, "active": False}, open(out, "w", encoding="utf-8"), indent=2)
print("saved", len(nodes), "nodes")
