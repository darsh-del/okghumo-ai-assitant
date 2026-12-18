"""POST /partner/chat: the dashboard's golden-test / Test-tab contract (separate key from /admin/session-summaries)."""
import os
from types import SimpleNamespace as NS

from fastapi.testclient import TestClient

os.environ.update(OKGHUMO_MCP_URL="https://mcp.test/mcp")
import app.main as m  # noqa: E402
from app.credentials import NoCredential  # noqa: E402
from app.db import run  # noqa: E402
from app.main import app, get_client  # noqa: E402

c = TestClient(app)


class FakeClient:
    def __init__(self, text="the answer"):
        self.calls, self._text = [], text
        self.beta = NS(messages=NS(create=self._create))

    def _create(self, **kw):
        self.calls.append(kw)
        return NS(stop_reason="end_turn", content=[NS(type="text", text=self._text)])


def post(body, key="pkey"):
    return c.post("/partner/chat", json=body, headers={"Authorization": f"Bearer {key}"})


def req(msg="How were my sales?"):
    return {"session_id": "partner-golden-abc", "request_id": "r1", "messages": [{"role": "user", "content": msg}]}


def test_wrong_key_rejected(monkeypatch):
    monkeypatch.setenv("PARTNER_CHAT_API_KEY", "pkey")
    assert post(req(), key="wrong").status_code == 401


def test_happy_path_returns_contract_shape(monkeypatch):
    monkeypatch.setenv("PARTNER_CHAT_API_KEY", "pkey")
    m.mcp_token = lambda vid: "mcp-tok"
    app.dependency_overrides[get_client] = lambda: FakeClient("the answer")
    try:
        r = post(req())
    finally:
        app.dependency_overrides.pop(get_client, None)
    assert r.status_code == 200
    body = r.json()
    assert body == {"reply": "the answer", "error": None, "handoff": False, "handoff_reason": None}


def test_uses_the_fixed_partner_vendor_id(monkeypatch):
    monkeypatch.setenv("PARTNER_CHAT_API_KEY", "pkey")
    seen = []
    m.mcp_token = lambda vid: seen.append(vid) or "mcp-tok"
    app.dependency_overrides[get_client] = lambda: FakeClient()
    try:
        post(req())
    finally:
        app.dependency_overrides.pop(get_client, None)
    assert seen == [m.PARTNER_VENDOR_ID]


def test_no_credential_is_a_200_with_error_field_not_a_4xx(monkeypatch):
    monkeypatch.setenv("PARTNER_CHAT_API_KEY", "pkey")

    def raise_no_cred(vid):
        raise NoCredential

    m.mcp_token = raise_no_cred
    r = post(req())
    assert r.status_code == 200
    body = r.json()
    assert body["reply"] is None and body["error"] and body["handoff"] is False


def test_never_recorded_into_session_summaries(monkeypatch):
    monkeypatch.setenv("PARTNER_CHAT_API_KEY", "pkey")
    run("DELETE FROM chat_turns")
    m.mcp_token = lambda vid: "mcp-tok"
    app.dependency_overrides[get_client] = lambda: FakeClient()
    try:
        post(req())
    finally:
        app.dependency_overrides.pop(get_client, None)
    assert not run(f"SELECT 1 FROM chat_turns WHERE vendor_id='{m.PARTNER_VENDOR_ID}'")
