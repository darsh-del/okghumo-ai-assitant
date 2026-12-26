"""app/config.py (provider switch) and app/mcp_client.py (client-side Okghumo MCP access)."""
import importlib
import os

import pytest

from app import config, mcp_client

# Captured BEFORE the conftest autouse fixture (every other test file's safety net) replaces these two
# names on the module: these tests exercise list_tools/call_tool's own caching/error-handling logic, by
# calling the real functions directly and only stubbing the lower-level _*_async they call into.
_real_list_tools = mcp_client.list_tools
_real_call_tool = mcp_client.call_tool


# ---------- provider config ----------
def test_default_provider_is_anthropic():
    assert config.LLM_PROVIDER == "anthropic"


def test_invalid_provider_rejected_at_import(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    with pytest.raises(RuntimeError):
        importlib.reload(config)
    monkeypatch.delenv("LLM_PROVIDER")
    importlib.reload(config)  # restore for every test after this one


def test_model_for_anthropic_defaults_and_overrides(monkeypatch):
    monkeypatch.delenv("CHAT_MODEL", raising=False)
    monkeypatch.delenv("REPORT_MODEL", raising=False)
    assert config.model_for("chat") == "claude-opus-5-5"
    assert config.model_for("report") == "claude-opus-5-5"  # falls back to chat model
    monkeypatch.setenv("REPORT_MODEL", "claude-haiku-5-5")
    assert config.model_for("report") == "claude-haiku-5-5"


def test_model_for_bedrock_requires_explicit_chat_model(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "bedrock")
    importlib.reload(config)
    try:
        monkeypatch.delenv("BEDROCK_CHAT_MODEL", raising=False)
        with pytest.raises(KeyError):
            config.model_for("chat")  # no safe cross-account default to fall back to
        monkeypatch.setenv("BEDROCK_CHAT_MODEL", "anthropic.claude-opus-4-5-v1:0")
        assert config.model_for("chat") == "anthropic.claude-opus-4-5-v1:0"
        assert config.model_for("report") == "anthropic.claude-opus-4-5-v1:0"  # falls back to chat
        monkeypatch.setenv("BEDROCK_REPORT_MODEL", "anthropic.claude-haiku-4-5-v1:0")
        assert config.model_for("report") == "anthropic.claude-haiku-4-5-v1:0"
    finally:
        monkeypatch.delenv("LLM_PROVIDER", raising=False)
        importlib.reload(config)


# ---------- client-side Okghumo MCP access ----------
@pytest.fixture(autouse=True)
def _reset_schema_cache():
    mcp_client._schema_cache, mcp_client._schema_at = None, 0.0
    yield
    mcp_client._schema_cache, mcp_client._schema_at = None, 0.0


def test_list_tools_caches_across_calls(monkeypatch):
    calls = []

    async def fake(token):
        calls.append(token)
        return [{"name": "get_bookings", "description": "", "input_schema": {}}]

    monkeypatch.setattr(mcp_client, "_list_tools_async", fake)
    assert _real_list_tools("t1") == [{"name": "get_bookings", "description": "", "input_schema": {}}]
    assert _real_list_tools("t2") == [{"name": "get_bookings", "description": "", "input_schema": {}}]
    assert calls == ["t1"]  # second call served from cache, never re-listed with t2's token


def test_list_tools_falls_back_to_stale_cache_on_refresh_error(monkeypatch):
    async def ok(token):
        return [{"name": "get_bookings", "description": "", "input_schema": {}}]
    monkeypatch.setattr(mcp_client, "_list_tools_async", ok)
    _real_list_tools("t1")
    mcp_client._schema_at = 0.0  # force the TTL to look expired

    async def boom(token):
        raise ConnectionError("down")
    monkeypatch.setattr(mcp_client, "_list_tools_async", boom)
    assert _real_list_tools("t1") == [{"name": "get_bookings", "description": "", "input_schema": {}}]  # stale, not an error


def test_list_tools_raises_when_no_cache_and_server_unreachable(monkeypatch):
    async def boom(token):
        raise ConnectionError("down")
    monkeypatch.setattr(mcp_client, "_list_tools_async", boom)
    with pytest.raises(mcp_client.MCPUnavailable):
        _real_list_tools("t1")


def test_call_tool_success_and_tool_reported_error(monkeypatch):
    # _call_tool_async's own contract (see app/mcp_client.py) is "-> str", already extracted/prefixed;
    # that extraction itself isn't exercised here, only call_tool()'s thin sync/error wrapper around it.
    async def fake(token, name, arguments):
        return "error: bad input" if name == "boom" else "42 bookings"

    monkeypatch.setattr(mcp_client, "_call_tool_async", fake)
    assert _real_call_tool("t", "get_bookings", {}) == "42 bookings"
    assert _real_call_tool("t", "boom", {}) == "error: bad input"


def test_call_tool_network_failure_is_a_clean_error_string(monkeypatch):
    async def boom(token, name, arguments):
        raise ConnectionError("down")
    monkeypatch.setattr(mcp_client, "_call_tool_async", boom)
    assert _real_call_tool("t", "get_bookings", {}).startswith("error:")
