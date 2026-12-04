"""Dashboard data. Real sources only; anything without one is empty/None (never made up).

- Bucky (Bucketlistt WhatsApp bot): Inbox / Results / Activity / agent counts come from its session summaries (app/bucky.py).
- Okghumo assistant, voice agent, knowledge, campaigns, templates: no source wired yet -> empty.
Not tracked anywhere yet (shown as "—"): cost, time to first reply, chat ratings.
"""
from collections import Counter
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from app import bucky

AGENTS = [
    {"id": "bucky", "name": "Bucky", "company": "Bucketlistt", "kind": "chat", "status": "live",
     "channels": ["WhatsApp", "Web"], "owner": "Owner",
     "description": "Bucketlistt's WhatsApp concierge for adventure experiences. Answers questions, quotes prices and live offers, captures leads and hands over to a person.",
     "next": "Connect more of its analytics"},
    {"id": "okghumo", "name": "Okghumo Vendor Assistant", "company": "Okghumo", "kind": "chat", "status": "live",
     "channels": ["Web", "WhatsApp"], "owner": "Owner",
     "description": "Read-only analytics assistant for Okghumo vendors: sales, bookings, collections, agent outstandings and scheduled reports. Each vendor sees only their own data.",
     "next": "Connect its conversation log"},
    {"id": "voice", "name": "Voice Concierge (in-house)", "company": "Bucketlistt", "kind": "voice", "status": "building",
     "channels": ["Phone"], "owner": "Owner",
     "description": "In-house voice calling agent for booking enquiries and follow-up calls: speech-to-text, shared knowledge, and a hand-off to a person.",
     "next": "Pick a speech provider"},
]
SCOPES = {"bucky"}  # agents whose conversations come from Bucky


def _day(r):
    try:
        return datetime.fromisoformat(str(r.get("ended_at", "")).replace("Z", "+00:00"))
    except ValueError:
        return None


def _handoff(r) -> bool:
    return r.get("outcome") == "handed_off" or r.get("handoff_reason") not in (None, "", "none")


def _row(r) -> dict:
    info = r.get("user_info") if isinstance(r.get("user_info"), dict) else {}
    sid = str(r.get("session_id", ""))
    return {"id": sid, "agent": "Bucky", "agent_id": "bucky", "customer": str(info.get("name") or "Visitor"),
            "channel": "WhatsApp" if sid.startswith("wa-") else "Web", "started": r.get("ended_at"),
            "status": "handoff" if _handoff(r) else "open" if r.get("requires_followup") else "resolved",
            "preview": str(r.get("summary", ""))[:160], "outcome": r.get("outcome"), "sentiment": r.get("sentiment")}


def conversations(agent=None, status=None):
    if agent and agent not in SCOPES:
        return []
    rows = [_row(r) for r in sorted(bucky.summaries(30), key=lambda r: str(r.get("ended_at")), reverse=True)]
    return [r for r in rows if not status or r["status"] == status]


def conversation(cid):
    r = next((r for r in bucky.summaries(90) if r.get("session_id") == cid), None)
    if not r:
        return None
    phone = str(r.get("verified_phone") or "")
    return _row(r) | {"summary": r.get("summary"), "topics": r.get("topics", []), "questions_asked": r.get("questions_asked", []),
                      "requires_followup": r.get("requires_followup"), "had_unanswered_question": r.get("had_unanswered_question"),
                      "handoff_reason": r.get("handoff_reason"), "tool_issues": r.get("tool_issues", []),
                      "message_count": r.get("message_count"), "phone": ("*" * max(0, len(phone) - 2) + phone[-2:]) if phone else None}


def _safe(days):
    try:
        return bucky.summaries(days), None
    except HTTPException as e:
        return [], e.detail


def stats(days):
    rows, note = _safe(days)
    n, ho = len(rows), sum(_handoff(r) for r in rows)
    return {"agents_live": sum(a["status"] == "live" for a in AGENTS), "agents_total": len(AGENTS), "conversations": n,
            "handled_pct": round(100 * (n - ho) / n) if n else None, "cost": None, "handoffs": ho, "first_reply_s": None, "note": note}


def chats(agent_id, days=None):
    return len(_safe(days or 90)[0]) if agent_id in SCOPES else 0


def results(days):
    rows = bucky.summaries(days)
    today = datetime.now(timezone.utc).date()
    per_day = Counter(d.date() for d in map(_day, rows) if d)
    series = [{"date": (today - timedelta(days=i)).isoformat(), "conversations": per_day.get(today - timedelta(days=i), 0)}
              for i in range(min(days, 30) - 1, -1, -1)]
    n = len(rows)
    qs = Counter(q.strip().lower() for r in rows for q in r.get("questions_asked", []) if isinstance(q, str))
    return {"series": series, "by_agent": {a["name"]: (n if a["id"] == "bucky" else 0) for a in AGENTS},
            "by_channel": dict(Counter(_row(r)["channel"] for r in rows)),
            "outcomes": dict(Counter(r.get("outcome") or "unknown" for r in rows)),
            "sentiment": dict(Counter(r.get("sentiment") or "unknown" for r in rows)),
            "handoff_reasons": dict(Counter(r["handoff_reason"] for r in rows if r.get("handoff_reason") not in (None, "", "none"))),
            "unanswered_pct": round(100 * sum(bool(r.get("had_unanswered_question")) for r in rows) / n) if n else None,
            "avg_messages": round(sum(r.get("message_count", 0) for r in rows) / n, 1) if n else None,
            "csat": None, "top_questions": [{"q": q, "n": c} for q, c in qs.most_common(8)]}


def activity():
    out = [{"at": r.get("ended_at"), "actor": "Bucky", "event": f"Chat ended ({r.get('outcome')}): {str(r.get('summary', ''))[:120]}"}
           for r in bucky.summaries(30)]
    return sorted(out, key=lambda e: str(e["at"]), reverse=True)[:100]


KNOWLEDGE: list = []
CAMPAIGNS: list = []
TEMPLATES: list = []


def suggestions():
    return [{"id": "s1", "title": "Review Bucky's hand-offs", "detail": "Chats passed to a person. See what Bucky couldn't handle.", "cta": "Open inbox", "to": "inbox"},
            {"id": "s2", "title": "Finish the voice agent", "detail": "Voice Concierge is still being built. Pick a speech provider and add call scripts.", "cta": "Open agents", "to": "agents"}]

