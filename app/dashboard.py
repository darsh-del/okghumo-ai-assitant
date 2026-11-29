"""Dashboard data API (/api/*). Every route needs one permission from app/perms.py, checked server-side.
Data is demo data for now (app/data.py)."""
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from app import data
from app.db import run
from app.users import require

router = APIRouter(prefix="/api")
RANGE = Query(7, ge=1, le=90)


@router.get("/agents")
def agents(_=Depends(require("agents.view"))):
    out = []
    for a in data.AGENTS:
        out.append(a | {"chats_7d": data.chats(a["id"], 7), "chats_total": data.chats(a["id"])})
    return out


@router.get("/stats")
def stats(days: int = RANGE, _=Depends(require("home.view"))):
    return data.stats(days)


@router.get("/suggestions")
def suggestions(_=Depends(require("home.view"))):
    return data.suggestions()


class AskIn(BaseModel):
    q: str = Field(min_length=1, max_length=500)


@router.post("/ask")
def ask(body: AskIn, _=Depends(require("home.view"))):
    return {"reply": data.ask(body.q)}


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
    return data.ACTIVITY


@router.get("/campaigns")
def campaigns(_=Depends(require("campaigns.view"))):
    return data.CAMPAIGNS


@router.get("/templates")
def templates(_=Depends(require("templates.view"))):
    return data.TEMPLATES


# ---- offers (real data, stored in this app's DB; admin-managed) ----
class OfferIn(BaseModel):
    title: str = Field(min_length=1, max_length=80)
    description: str = Field(default="", max_length=500)
    code: str = Field(default="", max_length=30)
    discount: str = Field(default="", max_length=30)   # free text, e.g. "10%" or "₹200 off"
    valid_until: str = Field(default="", max_length=10)  # YYYY-MM-DD or empty


class OfferPatch(BaseModel):
    active: bool


@router.get("/offers")
def offers(_=Depends(require("offers.view"))):
    return [dict(r) | {"active": bool(r["active"])} for r in run("SELECT * FROM offers ORDER BY id DESC")]


@router.post("/offers", status_code=201)
def add_offer(body: OfferIn, _=Depends(require("offers.manage"))):
    run("INSERT INTO offers(title,description,code,discount,valid_until,created_at) VALUES(?,?,?,?,?,datetime('now'))",
        (body.title, body.description, body.code, body.discount, body.valid_until))
    return offers(_)[0]


@router.patch("/offers/{oid}")
def patch_offer(oid: int, body: OfferPatch, _=Depends(require("offers.manage"))):
    run("UPDATE offers SET active=? WHERE id=?", (int(body.active), oid))
    r = run("SELECT * FROM offers WHERE id=?", (oid,))
    if not r:
        raise HTTPException(404, "no such offer")
    return dict(r[0]) | {"active": bool(r[0]["active"])}


@router.delete("/offers/{oid}", status_code=204)
def del_offer(oid: int, _=Depends(require("offers.manage"))):
    run("DELETE FROM offers WHERE id=?", (oid,))
