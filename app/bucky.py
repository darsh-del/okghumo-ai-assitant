"""Server-side read-only client for the Bucky chatbot (Bucketlistt's WhatsApp bot).

The browser NEVER sees a Bucky key or URL: it talks to /api/* here, we check the dashboard user's permission, then call Bucky.
Only the read-only BUCKY_DASHBOARD_API_KEY is used (session summaries -> Inbox / Results / Activity / Ask snapshot).
There is deliberately NO admin key: Bucky's admin API (offers, prompt drafts/rollback) can change what Bucky says to customers.
Unset URL/key -> 503 "not connected" (same convention as Bucky). All paths are fixed strings (no SSRF).
"""
import logging
import os
import time

import httpx
from fastapi import HTTPException

from app import logs

log = logging.getLogger("bucky")
_transport = None  # tests inject httpx.MockTransport here


def configured() -> dict:
    return {"url": bool(os.environ.get("BUCKY_API_URL")), "dashboard": bool(os.environ.get("BUCKY_DASHBOARD_API_KEY"))}


def get(path: str, params: dict | None = None):
    """Read-only GET with the dashboard key. Upstream 404/422 pass through; auth/availability problems become 502/503."""
    base, token = os.environ.get("BUCKY_API_URL", "").rstrip("/"), os.environ.get("BUCKY_DASHBOARD_API_KEY", "")
    if not base or not token:
        raise HTTPException(503, "Bucky is not connected (set BUCKY_API_URL and BUCKY_DASHBOARD_API_KEY)")
    try:
        with httpx.Client(timeout=15, transport=_transport) as c:
            r = c.get(base + path, params=params, headers={"Authorization": f"Bearer {token}"})
    except httpx.HTTPError as e:
        logs.event(log, "bucky_unreachable", logging.WARNING, path=path, error=type(e).__name__)
        raise HTTPException(502, "Bucky is unreachable")
    if r.status_code in (404, 422):
        raise HTTPException(r.status_code, _detail(r))
    if r.status_code == 401:
        raise HTTPException(502, "Bucky rejected our key (check BUCKY_DASHBOARD_API_KEY)")
    if r.status_code == 503:
        raise HTTPException(503, "Bucky has this feature switched off")
    if r.status_code >= 400:
        logs.event(log, "bucky_error", logging.WARNING, path=path, status=r.status_code)
        raise HTTPException(502, f"Bucky returned {r.status_code}")
    return r.json() if r.content else None


def _detail(r) -> str:
    try:
        d = r.json()
        return str(d.get("detail") or d.get("error") or r.status_code)
    except ValueError:
        return str(r.status_code)


_cache: dict = {}


def summaries(days: int) -> list[dict]:
    """Session summaries ended in the last `days` days. Cached 60 s (Bucky loads its whole file per call).
    ponytail: Bucky has no pagination yet (see its API plan); add limit/cursor here when it does."""
    hit = _cache.get(days)
    if hit and hit[0] > time.time():
        return hit[1]
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - days * 86400))
    rows = get("/api/admin/session-summaries", {"since": since}).get("summaries", [])
    _cache[days] = (time.time() + 60, rows)
    return rows
