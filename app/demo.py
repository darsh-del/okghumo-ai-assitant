"""DEMO data for the dashboard (deterministic, generated in memory, nothing stored).

Replace each function with a real query when the matching feature ships; the API shapes in app/dashboard.py
stay the same. Nothing here touches Okghumo or Bucketlistt systems.
"""
import random
from datetime import datetime, timedelta, timezone

R = random.Random(7)
NOW = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)

AGENTS = [
    {"id": "aanya", "name": "Aanya – bucketlistt.com", "company": "Bucketlistt", "kind": "chat", "status": "live",
     "channels": ["Website", "WhatsApp"], "owner": "Owner",
     "description": "Consumer booking assistant for bucketlistt.com (adventure experiences: bungee, rafting, paragliding and more). Answers questions, suggests activities and helps people book.",
     "next": "Put it on WhatsApp"},
    {"id": "okghumo", "name": "Okghumo Vendor Assistant", "company": "Okghumo", "kind": "chat", "status": "live",
     "channels": ["Web", "WhatsApp"], "owner": "Owner",
     "description": "Read-only analytics assistant for Okghumo vendors: sales, bookings, collections, agent outstandings and scheduled reports. Each vendor sees only their own data.",
     "next": "Add more report templates"},
    {"id": "voice", "name": "Voice Concierge (in-house)", "company": "Bucketlistt", "kind": "voice", "status": "building",
     "channels": ["Phone"], "owner": "Owner",
     "description": "In-house voice calling agent for booking enquiries and follow-up calls. Speech-to-text, the same knowledge as Aanya, and a hand-off to a person.",
     "next": "Pick a speech provider"},
]
COMPANIES = ["Bucketlistt", "Okghumo"]
ACTIVITIES = ["Bungee jumping", "River rafting", "Paragliding", "Scuba diving", "Zipline", "Camping", "Skydiving"]
NAMES = ["Aarav", "Priya", "Rohan", "Isha", "Kabir", "Meera", "Vikram", "Ananya", "Dev", "Sara", "Neha", "Arjun"]
TOPICS = {  # first customer line, assistant reply
    "Aanya": [("Is bungee jumping safe for a 16 year old?", "Our Rishikesh bungee needs 12+ with a guardian's consent. Want me to check dates this weekend?"),
              ("What's the price for rafting in Rishikesh?", "The 16 km rafting is from ₹999 per person. Shall I check availability for your group?"),
              ("Can I reschedule my paragliding booking?", "Yes, free reschedule up to 24 hours before. Share your booking id and I'll guide you."),
              ("Any weekend plans near Delhi?", "Try rafting in Rishikesh or camping in Kanatal. How many people are going?")],
    "Okghumo": [("How were my sales this month?", "Sales are up 12% vs last month. Online 64%, agents 36%."),
                ("Which agent owes me the most?", "Himalaya Travels has the highest outstanding balance."),
                ("Send me a daily summary at 8am", "I can schedule that. Reply YES to confirm."),
                ("Show cancelled bookings this week", "There were 4 cancellations this week, 2 of them paragliding.")],
}


def _convos():
    out = []
    for i in range(48):
        ag = R.choices(AGENTS[:2], weights=[3, 2])[0]
        q, a = R.choice(TOPICS[ag["name"].split(" ")[0]])
        at = NOW - timedelta(hours=R.randint(1, 24 * 30), minutes=R.randint(0, 59))
        handoff = R.random() < 0.12
        who = R.choice(NAMES)
        msgs = [{"role": "user", "text": q}, {"role": "assistant", "text": a},
                {"role": "user", "text": R.choice(["Thanks!", "Okay, how do I pay?", "Can you check this Saturday?", "Great, book it."])}]
        if handoff:
            msgs.append({"role": "assistant", "text": "I'm passing you to a teammate who can help with this."})
        else:
            msgs.append({"role": "assistant", "text": "Done. Anything else I can help with?"})
        out.append({"id": f"c{i + 1:03d}", "agent": ag["name"], "agent_id": ag["id"], "customer": who,
                    "channel": R.choice(ag["channels"]), "started": at.isoformat(), "messages": msgs,
                    "status": "handoff" if handoff else R.choice(["resolved", "resolved", "open"]),
                    "csat": None if handoff else R.choice([4, 5, 5, 5, 3, None]), "cost": round(R.uniform(0.4, 3.2), 2)})
    return sorted(out, key=lambda c: c["started"], reverse=True)


CONVOS = _convos()


def conversations(agent=None, status=None):
    return [{k: v for k, v in c.items() if k != "messages"} | {"preview": c["messages"][0]["text"]}
            for c in CONVOS if (not agent or c["agent_id"] == agent) and (not status or c["status"] == status)]


def conversation(cid):
    return next((c for c in CONVOS if c["id"] == cid), None)


def _within(days):
    cut = NOW - timedelta(days=days)
    return [c for c in CONVOS if datetime.fromisoformat(c["started"]) >= cut]


def stats(days):
    cs = _within(days)
    n = len(cs)
    ho = sum(c["status"] == "handoff" for c in cs)
    return {"agents_live": sum(a["status"] == "live" for a in AGENTS), "agents_total": len(AGENTS), "conversations": n,
            "handled_pct": round(100 * (n - ho) / n) if n else None, "cost": round(sum(c["cost"] for c in cs) * 83),  # INR
            "handoffs": ho, "first_reply_s": 3 if n else None}


def results(days):
    cs = _within(days)
    series = []
    for d in range(min(days, 30) - 1, -1, -1):
        day = (NOW - timedelta(days=d)).date()
        series.append({"date": day.isoformat(), "conversations": sum(datetime.fromisoformat(c["started"]).date() == day for c in cs),
                       "bookings": R.randint(1, 9) if days > 1 else 0})
    by_agent = {a["name"]: sum(c["agent_id"] == a["id"] for c in cs) for a in AGENTS}
    by_channel: dict = {}
    for c in cs:
        by_channel[c["channel"]] = by_channel.get(c["channel"], 0) + 1
    return {"series": series, "by_agent": by_agent, "by_channel": by_channel,
            "csat": round(sum(c["csat"] for c in cs if c["csat"]) / max(1, sum(bool(c["csat"]) for c in cs)), 1),
            "top_questions": [{"q": q, "n": R.randint(4, 30)} for q, _ in TOPICS["Aanya"] + TOPICS["Okghumo"]]}


KNOWLEDGE = [
    {"id": "k1", "title": "Bucketlistt activity catalogue", "agent": "Aanya", "type": "Catalogue", "size": "212 activities", "updated": "2 days ago", "status": "synced"},
    {"id": "k2", "title": "Cancellation & reschedule policy", "agent": "Aanya", "type": "Policy", "size": "1 page", "updated": "1 week ago", "status": "synced"},
    {"id": "k3", "title": "Safety & age rules by activity", "agent": "Aanya, Voice", "type": "Policy", "size": "3 pages", "updated": "1 week ago", "status": "synced"},
    {"id": "k4", "title": "Okghumo analysis tools (read-only)", "agent": "Okghumo", "type": "Live data", "size": "9 tools", "updated": "live", "status": "live"},
    {"id": "k5", "title": "Voice call scripts (draft)", "agent": "Voice", "type": "Script", "size": "5 flows", "updated": "today", "status": "draft"},
]
ACTIVITY = [
    {"at": (NOW - timedelta(minutes=m)).isoformat(), "actor": a, "event": e}
    for m, a, e in [(12, "Aanya", "Handed a conversation to a person (refund question)"), (55, "Okghumo Assistant", "Delivered a scheduled sales report (PDF)"),
                    (190, "Owner", "Edited knowledge: Cancellation & reschedule policy"), (420, "Aanya", "Answered 18 conversations on the website"),
                    (1300, "Owner", "Created agent: Voice Concierge (in-house)"), (2800, "Okghumo Assistant", "Daily report for 8 vendors delivered")]]
CAMPAIGNS = [
    {"id": "m1", "name": "Weekend rafting nudge", "agent": "Aanya", "channel": "WhatsApp", "status": "draft", "audience": "Past rafting customers", "sent": 0, "replied": 0},
    {"id": "m2", "name": "Vendor daily summary (8am)", "agent": "Okghumo", "channel": "WhatsApp", "status": "running", "audience": "Opted-in vendors", "sent": 412, "replied": 57},
    {"id": "m3", "name": "Abandoned booking follow-up call", "agent": "Voice", "channel": "Phone", "status": "planned", "audience": "Unpaid carts", "sent": 0, "replied": 0},
]
TEMPLATES = [
    {"id": "t1", "name": "Booking confirmation", "channel": "WhatsApp", "category": "Utility", "status": "approved", "body": "Hi {{1}}, your {{2}} is confirmed for {{3}}."},
    {"id": "t2", "name": "Daily vendor summary", "channel": "WhatsApp", "category": "Utility", "status": "approved", "body": "Your daily summary is ready. Reply to view."},
    {"id": "t3", "name": "Reschedule reminder", "channel": "WhatsApp", "category": "Utility", "status": "pending", "body": "Hi {{1}}, need to change your {{2}}? Reply RESCHEDULE."},
]


def suggestions():
    return [{"id": "s1", "title": "Finish the voice agent", "detail": "Voice Concierge is still being built. Pick a speech provider and add call scripts.", "cta": "Open agent", "to": "agents"},
            {"id": "s2", "title": "Set your business hours", "detail": "No hours set, so hand-off alerts go out at any hour.", "cta": "Set up", "to": "settings"},
            {"id": "s3", "title": "Review 3 hand-offs", "detail": "People asked for a person this week. Check what the bot couldn't answer.", "cta": "Review", "to": "inbox"}]


def ask(q: str) -> str:
    """Tiny keyword answer over the demo data. ponytail: swap for a real model call over real stats later."""
    q = q.lower()
    s = stats(7)
    if "hand" in q or "person" in q:
        return f"{s['handoffs']} conversations were passed to a person in the last 7 days. Open Inbox and filter by hand-off."
    if "cost" in q or "spend" in q:
        return f"The agents cost about ₹{s['cost']} in the last 7 days."
    if "agent" in q or "live" in q:
        return f"{s['agents_live']} of {s['agents_total']} agents are live. The voice agent is still being built."
    return f"Last 7 days: {s['conversations']} conversations, {s['handled_pct']}% handled without a person. Ask about hand-offs, cost or agents."
