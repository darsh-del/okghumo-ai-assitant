"""Provider switch (app/config.py): on LLM_PROVIDER=bedrock, Okghumo MCP tool calls must run through
app/mcp_client.py (client-side) instead of Anthropic's server-side MCP connector -- Bedrock has no such
connector. On LLM_PROVIDER=anthropic (default, tested in test_chat.py/test_whatsapp.py/test_schedules.py
/test_isolation.py), nothing here applies: Anthropic's own connector keeps running exactly as in
production, never touching app/mcp_client.py at all. This file only covers the bedrock branch and the
exact point where assistant.ask() decides which one to use.
"""
import os
from types import SimpleNamespace as NS

import jwt
import pytest
from fastapi.testclient import TestClient

os.environ.update(JWT_SECRET="s", OKGHUMO_MCP_URL="https://mcp.test/mcp")
import app.main as m  # noqa: E402
import app.mcp_client as mcp_client  # noqa: E402
import app.whatsapp as w  # noqa: E402
from app import assistant, config  # noqa: E402
from app.main import app, get_client  # noqa: E402
from app.rbac import READ_ONLY_TOOLS  # noqa: E402

c = TestClient(app)


@pytest.fixture(autouse=True)
def _bedrock(monkeypatch):
    """Flip the provider for every test in this file; assistant.ask() reads config.LLM_PROVIDER live,
    so no reload is needed -- same mechanism a real deploy would use (set the env var, restart)."""
    monkeypatch.setattr(config, "LLM_PROVIDER", "bedrock")
    monkeypatch.setenv("BEDROCK_CHAT_MODEL", "anthropic.claude-opus-4-5-v1:0")
    yield


def okghumo_tool_names(tools: list[dict]) -> list[str]:
    return [t["name"] for t in tools if t["name"] in READ_ONLY_TOOLS]


def app_tool_names(tools: list[dict]) -> list[str]:
    return [t["name"] for t in tools if t["name"] not in READ_ONLY_TOOLS]


class FakeClient:
    """Plain Anthropic-SDK-shaped fake, but via `.messages` (never `.beta`): the bedrock branch must
    never even try the connector-only `.beta.messages.create` call."""
    def __init__(self, *script):
        self.script, self.calls = list(script), []
        self.messages = NS(create=self._create)

    def _create(self, **kw):
        self.calls.append(kw)
        blocks = self.script.pop(0) if self.script else [NS(type="text", text="ok")]
        return NS(stop_reason="tool_use" if any(b.type == "tool_use" for b in blocks) else "end_turn", content=blocks)


def tool(name, inp, i="t1"): return NS(type="tool_use", id=i, name=name, input=inp)
def text(t): return NS(type="text", text=t)


def chat_call(role, fake, content="what are my sales?"):
    m.mcp_token = lambda vid: "mcp-tok"
    app.dependency_overrides[get_client] = lambda: fake
    h = {"Authorization": "Bearer " + jwt.encode({"role": role, "sub": "v1"}, "s", algorithm="HS256")}
    return TestClient(app).post("/chat", json={"messages": [{"role": "user", "content": content}]}, headers=h)


# ---------- the branch point itself ----------
def test_bedrock_never_sends_mcp_servers_or_beta_and_picks_bedrock_model():
    f = FakeClient()
    r = chat_call("admin", f)
    assert r.status_code == 200
    call = f.calls[0]
    assert "mcp_servers" not in call and "betas" not in call
    assert call["model"] == "anthropic.claude-opus-4-5-v1:0"


def test_anthropic_default_is_unaffected_by_this_fixture_file_existing(monkeypatch):
    """Sanity check that flipping the module-level config back to anthropic inside a bedrock-fixtured
    test genuinely restores the connector path -- proves the branch, not just that bedrock "looks" different."""
    monkeypatch.setattr(config, "LLM_PROVIDER", "anthropic")  # stacks on the file's autouse fixture, auto-restored
    f = NS(calls=[])
    f.beta = NS(messages=NS(create=lambda **kw: (f.calls.append(kw), NS(stop_reason="end_turn", content=[text("hi")]))[1]))
    chat_call("admin", f)
    assert "mcp_servers" in f.calls[0] and "betas" in f.calls[0]


# ---------- tool assembly mirrors the role allowlist, same as the connector path ----------
def test_bedrock_viewer_gets_allowlist_only_as_plain_client_tools():
    f = FakeClient()
    r = chat_call("viewer", f)
    assert r.status_code == 200 and r.json()["reply"] == "ok"
    names = okghumo_tool_names(f.calls[0]["tools"])
    assert "get_bookings" not in names and set(names) <= READ_ONLY_TOOLS


def test_bedrock_admin_gets_every_read_only_tool():
    f = FakeClient()
    chat_call("admin", f)
    assert set(okghumo_tool_names(f.calls[0]["tools"])) == READ_ONLY_TOOLS


def test_bedrock_still_offers_propose_and_pdf_tools_alongside_okghumo_ones():
    f = FakeClient()
    chat_call("vendor", f)
    assert app_tool_names(f.calls[0]["tools"]) == ["propose_schedule", "propose_cancel", "list_schedules", "create_pdf_report"]


# ---------- an actual Okghumo tool call resolves client-side ----------
def test_bedrock_resolves_a_real_okghumo_tool_call_through_mcp_client(monkeypatch):
    calls = []
    monkeypatch.setattr(mcp_client, "call_tool", lambda token, name, args: calls.append((token, name, args)) or "Sales: 5 bookings")
    f = FakeClient([tool("get_analysis_summary", {"period": "today"})], [text("You had 5 bookings today.")])
    r = chat_call("vendor", f)
    assert r.status_code == 200
    assert r.json()["reply"] == "You had 5 bookings today." and r.json()["tools_used"] == ["get_analysis_summary"]
    assert calls == [("mcp-tok", "get_analysis_summary", {"period": "today"})]
    # the result fed back to the model is exactly what call_tool returned, as an ordinary tool_result
    sent = f.calls[1]["messages"][-1]["content"]
    assert sent[0]["type"] == "tool_result" and sent[0]["content"] == "Sales: 5 bookings"


def test_bedrock_refuses_to_call_a_tool_outside_the_role_allowlist(monkeypatch):
    calls = []
    monkeypatch.setattr(mcp_client, "call_tool", lambda token, name, args: calls.append(name) or "should never run")
    # "viewer" doesn't have get_bookings; a model hallucinating the name must not reach mcp_client at all
    f = FakeClient([tool("get_bookings", {})], [text("sorry")])
    chat_call("viewer", f)
    assert calls == []
    sent = f.calls[1]["messages"][-1]["content"]
    assert sent[0]["is_error"] and "unknown tool" in sent[0]["content"]  # Combo never finds it among any handler's tools


def test_bedrock_tool_reported_error_is_fed_back_as_is_error(monkeypatch):
    monkeypatch.setattr(mcp_client, "call_tool", lambda token, name, args: "error: bad date range")
    f = FakeClient([tool("get_bookings", {})], [text("sorry, couldn't check that")])
    chat_call("staff", f)
    sent = f.calls[1]["messages"][-1]["content"]
    assert sent[0]["is_error"] and sent[0]["content"] == "error: bad date range"


# ---------- the Okghumo MCP server itself being unreachable fails closed ----------
def test_bedrock_mcp_server_unreachable_is_502_not_a_crash(monkeypatch):
    monkeypatch.setattr(mcp_client, "list_tools", lambda token: (_ for _ in ()).throw(mcp_client.MCPUnavailable("down")))
    f = FakeClient()
    r = chat_call("viewer", f)
    assert r.status_code == 502 and not f.calls


def test_bedrock_whatsapp_mcp_server_unreachable_sends_friendly_reply(monkeypatch):
    sent = []
    monkeypatch.setattr(w, "_graph", lambda p: sent.append(p) if "text" in p else None)
    monkeypatch.setattr(w.assistant, "get_client", lambda: FakeClient())
    monkeypatch.setattr(w, "token", lambda phone: {"role": "vendor", "mcpAccessToken": "tA"})
    monkeypatch.setattr(mcp_client, "list_tools", lambda token: (_ for _ in ()).throw(mcp_client.MCPUnavailable("down")))
    w._hits.clear(); w._hist.clear()
    w._answer("919800000001", "sales?", "wamid1")
    assert any("available right now" in p["text"]["body"] for p in sent)


# ---------- max steps: Okghumo calls DO count on bedrock (unlike the connector path) ----------
def test_bedrock_tool_loop_is_capped_including_okghumo_calls(monkeypatch):
    monkeypatch.setattr(mcp_client, "call_tool", lambda token, name, args: "ok")
    f = FakeClient(*[[tool("get_analysis_summary", {}, f"t{i}")] for i in range(20)])
    chat_call("vendor", f)
    assert len(f.calls) == assistant.MAX_STEPS_BEDROCK
