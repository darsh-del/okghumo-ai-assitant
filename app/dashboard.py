"""Dashboard data API (/api/*). Every route needs one permission from app/perms.py, checked server-side.
Data comes from app/data.py (Bucky summaries; empty where no source exists)."""
from fastapi import APIRouter, Depends, HTTPException, Query

from app import bucky, data
from app.users import require

router = APIRouter(prefix="/api")
RANGE = Query(7, ge=1, le=90)


@router.get("/agents")
def agents(_=Depends(require("agents.view"))):
    out = []
    for a in data.AGENTS:
        out.append(a | {"chats_7d": data.chats(a["id"], 7), "chats_total": data.chats(a["id"])})
    return out


@router.get("/bucky/status")
def bucky_status(_=Depends(require("home.view"))):
    return bucky.configured()


@router.get("/stats")
def stats(days: int = RANGE, _=Depends(require("home.view"))):
    return data.stats(days)


@router.get("/suggestions")
def suggestions(_=Depends(require("home.view"))):
    return data.suggestions()


@router.get("/conversations")
def conversations(agent: str | None = None, status: str | None = None, _=Depends(require("inbox.view"))):
    return data.conversations(agent, status)


@router.get("/conversations/{cid}")
def conversation(cid: str, _=Depends(require("inbox.view"))):
    c = data.conversation(cid)
    if not c:
        raise HTTPException(404, "no such conversation")
    return c


@router.get("/results")
def results(days: int = RANGE, _=Depends(require("results.view"))):
    return data.results(days)


@router.get("/knowledge")
def knowledge(_=Depends(require("knowledge.view"))):
    return data.KNOWLEDGE


@router.get("/activity")
def activity(_=Depends(require("activity.view"))):
    return data.activity()


@router.get("/campaigns")
def campaigns(_=Depends(require("campaigns.view"))):
    return data.CAMPAIGNS


@router.get("/templates")
def templates(_=Depends(require("templates.view"))):
    return data.TEMPLATES
