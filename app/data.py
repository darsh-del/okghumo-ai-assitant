"""Dashboard data. NO dummy data: everything is empty/zero until the real sources are wired.

Each function is the seam for one real source (conversation log, WhatsApp/voice stores, ...). Keep the shapes in
app/dashboard.py. Agents below are configuration (what exists), not statistics. Nothing here touches Okghumo/Bucketlistt systems.
"""
AGENTS = [
    {"id": "okghumo", "name": "Okghumo Vendor Assistant", "company": "Okghumo", "kind": "chat", "status": "live",
     "channels": ["Web", "WhatsApp"], "owner": "Owner",
     "description": "Read-only analytics assistant for Okghumo vendors: sales, bookings, collections, agent outstandings and scheduled reports. Each vendor sees only their own data.",
     "next": "Connect its conversation log"},
    {"id": "voice", "name": "Voice Concierge (in-house)", "company": "Bucketlistt", "kind": "voice", "status": "building",
     "channels": ["Phone"], "owner": "Owner",
     "description": "In-house voice calling agent for booking enquiries and follow-up calls: speech-to-text, shared knowledge, and a hand-off to a person.",
     "next": "Pick a speech provider"},
]


def conversations(agent=None, status=None):
    return []  # TODO real conversation log


def conversation(cid):
    return None


def stats(days):
    return {"agents_live": sum(a["status"] == "live" for a in AGENTS), "agents_total": len(AGENTS), "conversations": 0,
            "handled_pct": None, "cost": 0, "handoffs": 0, "first_reply_s": None}


def results(days):
    return {"series": [], "by_agent": {a["name"]: 0 for a in AGENTS}, "by_channel": {}, "csat": None, "top_questions": []}


def chats(agent_id, days=None):
    return 0


KNOWLEDGE: list = []
ACTIVITY: list = []
CAMPAIGNS: list = []
TEMPLATES: list = []


def suggestions():
    return [{"id": "s1", "title": "Finish the voice agent", "detail": "Voice Concierge is still being built. Pick a speech provider and add call scripts.", "cta": "Open agent", "to": "agents"},
            {"id": "s2", "title": "Add your first offer", "detail": "Offers you add here will be what the agents can mention to customers.", "cta": "Add offer", "to": "offers"}]


def ask(q: str) -> str:
    """Answers only from the (currently empty) stats. ponytail: swap for a real model call over real stats later."""
    s = stats(7)
    return f"{s['agents_live']} of {s['agents_total']} agents are live. No conversations are recorded here yet, so there is nothing else to report."
