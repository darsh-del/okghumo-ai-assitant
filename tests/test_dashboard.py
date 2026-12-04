import json
import os

import jwt
import pytest
from fastapi.testclient import TestClient

from app import users
from app.db import run
from app.main import app

os.environ.update(SUPERADMIN_EMAIL="boss@example.com", SUPERADMIN_USERNAME="boss", SUPERADMIN_PASSWORD="correct-horse-1", COOKIE_SECURE="0")


# ---- Bucky proxy (httpx MockTransport stands in for Bucky; contract from Bucky's OFFERS_API.md / FEEDBACK_API.md) ----
import httpx  # noqa: E402

from app import bucky  # noqa: E402

CALLS = []


def fake_bucky(req: httpx.Request) -> httpx.Response:
    CALLS.append((req.method, req.url.path, req.headers["authorization"], req.read().decode()))
    p = req.url.path
    if p == "/api/admin/session-summaries":
        return httpx.Response(200, json={"summaries": [
            {"session_id": "wa-1", "ended_at": "2099-01-01T00:00:00Z", "message_count": 6, "summary": "Asked bungee price", "outcome": "answered",
             "sentiment": "positive", "requires_followup": False, "had_unanswered_question": False, "handoff_reason": "none",
             "topics": ["bungee"], "questions_asked": ["Price?"], "tool_issues": [], "user_info": {"name": "Manish"}, "verified_phone": "918860270303"},
            {"session_id": "web-2", "ended_at": "2099-01-01T00:00:00Z", "message_count": 3, "summary": "Wants human", "outcome": "handed_off",
             "sentiment": "frustrated", "requires_followup": True, "had_unanswered_question": True, "handoff_reason": "complaint"}]})
    return httpx.Response(404, json={"detail": "not found"})


@pytest.fixture
def bk(monkeypatch):
    CALLS.clear()
    monkeypatch.setattr(bucky, "_transport", httpx.MockTransport(fake_bucky))
    monkeypatch.setattr(bucky, "_cache", {})
    monkeypatch.setenv("BUCKY_API_URL", "http://bucky.test")
    monkeypatch.setenv("BUCKY_DASHBOARD_API_KEY", "dash-k")


@pytest.fixture(autouse=True)
def seed():
    run("DELETE FROM users")
    users._fails.clear()
    users.ensure_superadmin()


def client():
    return TestClient(app, base_url="http://localhost")


def login(who="boss", pw="correct-horse-1"):
    c = client()
    return c, c.post("/api/auth/login", json={"login": who, "password": pw})


def make_user(admin, role="user", name="bob"):
    return admin.post("/api/users", json={"email": f"{name}@example.com", "username": name, "password": "long-enough-pw", "role": role})


def test_login_by_email_or_username_and_wrong_password():
    assert login("boss")[1].status_code == 200
    assert login("BOSS@example.com")[1].json()["is_super"] is True
    assert login("boss", "nope")[1].status_code == 401
    assert login("ghost", "x")[1].status_code == 401


def test_lockout_after_5_failures():
    for _ in range(5):
        login("boss", "bad")
    assert login("boss")[1].status_code == 429


def test_no_cookie_no_access():
    assert client().get("/api/me").status_code == 401
    assert client().get("/api/agents").status_code == 401


def test_user_is_limited_admin_is_not(bk):
    admin, _ = login()
    assert make_user(admin).status_code == 201
    u, r = login("bob", "long-enough-pw")
    assert r.json()["role"] == "user" and "users.manage" not in r.json()["perms"]
    for ok in ("/api/agents", "/api/stats", "/api/conversations", "/api/results"):
        assert u.get(ok).status_code == 200, ok
    for no in ("/api/knowledge", "/api/activity", "/api/campaigns", "/api/templates", "/api/users"):
        assert u.get(no).status_code == 403, no
    assert u.post("/api/users", json={}).status_code == 403
    for yes in ("/api/knowledge", "/api/activity", "/api/campaigns", "/api/templates", "/api/users"):
        assert admin.get(yes).status_code == 200, yes


def test_no_dummy_data_and_aanya_gone():
    admin, _ = login()
    assert [a["id"] for a in admin.get("/api/agents").json()] == ["bucky", "okghumo", "voice"]
    for p in ("knowledge", "campaigns", "templates"):
        assert admin.get(f"/api/{p}").json() == [], p


def test_role_change_applies_immediately():
    admin, _ = login()
    uid = make_user(admin).json()["id"]
    u, _ = login("bob", "long-enough-pw")
    assert u.get("/api/knowledge").status_code == 403
    admin.patch(f"/api/users/{uid}", json={"role": "admin"})
    assert u.get("/api/knowledge").status_code == 200
    admin.patch(f"/api/users/{uid}", json={"active": False})
    assert u.get("/api/me").status_code == 401


def test_super_admin_is_protected():
    admin, r = login()
    sid = r.json()["id"]
    assert admin.patch(f"/api/users/{sid}", json={"role": "user"}).status_code == 403
    assert admin.patch(f"/api/users/{sid}", json={"active": False}).status_code == 403


def test_dashboard_token_is_not_a_vendor_token_and_vice_versa():
    admin, _ = login()
    tok = admin.cookies["session"]
    assert TestClient(app).post("/chat", json={"messages": [{"role": "user", "content": "hi"}]},
                                headers={"Authorization": f"Bearer {tok}"}).status_code == 401  # aud=dashboard rejected by /chat
    vendor = jwt.encode({"sub": "1", "role": "admin"}, "s", algorithm="HS256")
    c = client()
    c.cookies.set("session", vendor)
    assert c.get("/api/me").status_code == 401  # vendor token (no aud) can't open the dashboard


def test_password_not_stored_plain():
    assert "correct-horse-1" not in run("SELECT pw_hash FROM users")[0]["pw_hash"]


def test_bucky_not_configured_is_503_not_a_crash(monkeypatch):
    monkeypatch.delenv("BUCKY_API_URL", raising=False)
    admin, _ = login()
    assert admin.get("/api/conversations").status_code == 503
    assert admin.get("/api/stats").json()["note"].startswith("Bucky is not connected")  # home still renders











def test_summaries_drive_inbox_results_and_mask_phone(bk):
    admin, _ = login()
    inbox = admin.get("/api/conversations").json()
    assert {c["status"] for c in inbox} == {"resolved", "handoff"} and {c["channel"] for c in inbox} == {"WhatsApp", "Web"}
    d = admin.get("/api/conversations/wa-1").json()
    assert d["phone"].endswith("03") and "88602" not in d["phone"]
    assert CALLS[-1][2] == "Bearer dash-k"  # read-only key for summaries
    r = admin.get("/api/results?days=90").json()
    assert r["outcomes"] == {"answered": 1, "handed_off": 1} and r["unanswered_pct"] == 50 and r["csat"] is None
    assert admin.get("/api/stats?days=90").json()["handoffs"] == 1


# ---- Ask assistant (Anthropic is faked; no network) ----
import anthropic  # noqa: E402

from app.main import get_client  # noqa: E402


class FakeAnthropic:
    def __init__(self, fail=False):
        self.calls, self.fail = [], fail
        self.messages = self

    def create(self, **kw):
        self.calls.append(kw)
        if self.fail:
            raise anthropic.APIConnectionError(request=httpx.Request("POST", "http://x"))
        blk = type("B", (), {"type": "text", "text": "Bucky is a WhatsApp concierge."})()
        return type("R", (), {"content": [blk], "stop_reason": "end_turn"})()


@pytest.fixture
def fake_ai(monkeypatch):
    f = FakeAnthropic()
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    app.dependency_overrides[get_client] = lambda: f
    yield f
    app.dependency_overrides.pop(get_client, None)


def q(text="What does Bucky do?"):
    return {"messages": [{"role": "user", "content": text}]}


def test_ask_answers_with_knowledge_and_snapshot_but_no_pii(bk, fake_ai):
    admin, _ = login()
    assert admin.post("/api/ask", json=q()).json()["reply"].startswith("Bucky is")
    call = fake_ai.calls[0]
    system = " ".join(b["text"] for b in call["system"])
    assert "request_human_handoff" in system and "Chats summarised: 2" in system  # knowledge + live aggregates
    assert "Manish" not in system and "918860270303" not in system and "88602" not in system  # no names/phones/chat text
    assert call["system"][0]["cache_control"] == {"type": "ephemeral"} and "tools" not in call  # cached knowledge; NO tools = read-only
    assert call["messages"] == [{"role": "user", "content": "What does Bucky do?"}]


def test_ask_when_bucky_down_still_answers_product_questions(fake_ai, monkeypatch):
    monkeypatch.delenv("BUCKY_API_URL", raising=False)
    admin, _ = login()
    assert admin.post("/api/ask", json=q()).status_code == 200
    assert "UNAVAILABLE" in fake_ai.calls[0]["system"][1]["text"]


def test_ask_input_validation_and_access(bk, fake_ai):
    admin, _ = login()
    bad = [{"messages": [{"role": "system", "content": "x"}]},                                   # no forged system role
           {"messages": [{"role": "user", "content": "a"}, {"role": "assistant", "content": "b"}]},  # must end on the user
           {"messages": [{"role": "user", "content": "x" * 2001}]},
           {"messages": [{"role": "user", "content": "x"}] * 21}, {"messages": []}]
    for b in bad:
        assert admin.post("/api/ask", json=b).status_code == 422, b
    assert client().post("/api/ask", json=q()).status_code == 401
    make_user(admin)
    u, _ = login("bob", "long-enough-pw")
    assert u.post("/api/ask", json=q()).status_code == 200  # the limited user role can use it


def test_ask_failures_and_rate_limit(bk, fake_ai, monkeypatch):
    admin, _ = login()
    fake_ai.fail = True
    assert admin.post("/api/ask", json=q()).status_code == 502
    fake_ai.fail = False
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    assert admin.post("/api/ask", json=q()).status_code == 503
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    from app import ratelimit
    ratelimit._hits.clear()
    codes = [admin.post("/api/ask", json=q()).status_code for _ in range(12)]
    assert codes[:10] == [200] * 10 and codes[10] == 429
