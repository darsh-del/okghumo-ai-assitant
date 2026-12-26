import os
import tempfile

from cryptography.fernet import Fernet

# set before app modules are imported; fresh DB per test session
os.environ.update(
    JWT_SECRET="s",
    CREDENTIAL_KEY=Fernet.generate_key().decode(),
    DB_PATH=os.path.join(tempfile.mkdtemp(), "t.db"),
    RATE_CHAT_PER_MIN="1000", RATE_CHAT_PER_HOUR="10000", RATE_CHAT_GLOBAL_PER_MIN="100000",  # tests hammer one vendor
    RATE_WA_PER_MIN="1000", WA_DEBOUNCE_S="0",
)

import pytest  # noqa: E402

# Fake Okghumo MCP tool schemas (one per READ_ONLY_TOOLS name), used by every test so assistant.ask()'s
# client-side MCP tool listing (app/mcp_client.py) never makes a real network call.
FAKE_MCP_TOOLS = None  # filled below, after app.rbac is importable


@pytest.fixture(autouse=True)
def _fresh_rate_limits():
    from app import ratelimit
    ratelimit._hits.clear()
    yield


@pytest.fixture(autouse=True)
def _fake_mcp_client(monkeypatch):
    """Stub out app/mcp_client.py everywhere: list_tools() returns one schema per allowed tool name
    (no input properties -- nothing here asserts on real Okghumo tool input shapes), call_tool() returns
    a fixed placeholder. A test that cares about a specific tool result monkeypatches call_tool again."""
    from app import mcp_client
    from app.rbac import READ_ONLY_TOOLS
    global FAKE_MCP_TOOLS
    if FAKE_MCP_TOOLS is None:
        FAKE_MCP_TOOLS = [{"name": n, "description": n, "input_schema": {"type": "object", "properties": {}}}
                          for n in sorted(READ_ONLY_TOOLS)]
    monkeypatch.setattr(mcp_client, "list_tools", lambda token: FAKE_MCP_TOOLS)
    monkeypatch.setattr(mcp_client, "call_tool", lambda token, name, args: "ok")
    yield
