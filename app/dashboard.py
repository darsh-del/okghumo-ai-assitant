"""Dashboard data API (/api/*). Every route needs one permission from app/perms.py, checked server-side.
Data is demo data for now (app/demo.py)."""
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from app import demo
from app.users import require

router = APIRouter(prefix="/api")
RANGE = Query(7, ge=1, le=90)


@router.get("/agents")
def agents(_=Depends(require("agents.view"))):
    out = []
    for a in demo.AGENTS:
        out.append(a | {"chats_7d": sum(c["agent_id"] == a["id"] for c in demo._within(7)),
                        "chats_total": sum(c["agent_id"] == a["id"] for c in demo.CONVOS)})
    return out


@router.get("/stats")
def stats(days: int = RANGE, _=Depends(require("home.view"))):
    return demo.stats(days)


@router.get("/suggestions")
def suggestions(_=Depends(require("home.view"))):
    return demo.suggestions()


class AskIn(BaseModel):
    q: str = Field(min_length=1, max_length=500)


@router.post("/ask")
def ask(body: AskIn, _=Depends(require("home.view"))):
    return {"reply": demo.ask(body.q)}


@router.get("/conversations")
def conversations(agent: str | None = None, status: str | None = None, _=Depends(require("inbox.view"))):
    return demo.conversations(agent, status)


@router.get("/conversations/{cid}")
def conversation(cid: str, _=Depends(require("inbox.view"))):
    c = demo.conversation(cid)
    if not c:
        raise HTTPException(404, "no such conversation")
    return c


@router.get("/results")
def results(days: int = RANGE, _=Depends(require("results.view"))):
    return demo.results(days)


@router.get("/knowledge")
def knowledge(_=Depends(require("knowledge.view"))):
    return demo.KNOWLEDGE


@router.get("/activity")
def activity(_=Depends(require("activity.view"))):
    return demo.ACTIVITY


@router.get("/campaigns")
def campaigns(_=Depends(require("campaigns.view"))):
    return demo.CAMPAIGNS


@router.get("/templates")
def templates(_=Depends(require("templates.view"))):
    return demo.TEMPLATES
