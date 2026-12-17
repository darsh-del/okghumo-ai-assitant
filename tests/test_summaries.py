"""app/summaries.py: session windowing, summarize-and-purge, and the dashboard read endpoint."""
import json
import os
from types import SimpleNamespace as NS

import jwt
import pytest
from fastapi.testclient import TestClient

os.environ["OKGHUMO_MCP_URL"] = "https://mcp.test/mcp"
from app import summaries  # noqa: E402
from app.db import run  # noqa: E402
from app.main import app  # noqa: E402

c = TestClient(app)


@pytest.fixture(autouse=True)
def clean():
    for t in ("chat_turns", "session_summaries", "summary_fails"):
        run(f"DELETE FROM {t}")
    yield


class FakeClient:
    def __init__(self, text):
        self.beta = NS(messages=NS(create=lambda **kw: NS(content=[NS(type="text", text=text)])))


GOOD = json.dumps({"summary": "Vendor asked about sales.", "topics": ["sales"], "questions_asked": ["sales?"],
                    "outcome": "resolved", "sentiment": "positive", "requires_followup": False,
                    "had_unanswered_question": False})


def test_same_vendor_within_gap_shares_one_session():
    summaries.record("v1", "hi", "hello")
    summaries.record("v1", "sales?", "here you go")
    rows = run("SELECT DISTINCT session_id FROM chat_turns WHERE vendor_id='v1'")
    assert len(rows) == 1


def test_gap_starts_a_new_session():
    summaries.record("v1", "hi", "hello")
    run("UPDATE chat_turns SET at = at - 7200")  # pretend the first exchange was 2h ago
    summaries.record("v1", "sales?", "here you go")
    rows = run("SELECT DISTINCT session_id FROM chat_turns WHERE vendor_id='v1'")
    assert len(rows) == 2


def test_summarize_due_stores_summary_and_purges_raw_turns(monkeypatch):
    summaries.record("v1", "hi", "hello")
    run("UPDATE chat_turns SET at = at - 7200")  # push the turn outside the gap
    n = summaries.summarize_due(FakeClient(GOOD))
    assert n == 1
    row = run("SELECT * FROM session_summaries WHERE vendor_id='v1'")[0]
    assert row["summary"] == "Vendor asked about sales."
    assert json.loads(row["topics"]) == ["sales"]
    assert row["outcome"] == "resolved"
    assert not run("SELECT 1 FROM chat_turns WHERE vendor_id='v1'")  # raw text purged


def test_summarize_due_retries_on_bad_json_then_falls_back_after_max_fails():
    summaries.record("v1", "hi", "hello")
    run("UPDATE chat_turns SET at = at - 7200")
    for _ in range(summaries.MAX_FAILS - 1):
        summaries.summarize_due(FakeClient("not json"))
        assert not run("SELECT 1 FROM session_summaries")  # still retrying
    summaries.summarize_due(FakeClient("not json"))
    row = run("SELECT * FROM session_summaries WHERE vendor_id='v1'")[0]
    assert row["summary"] == summaries._FALLBACK["summary"]
    assert not run("SELECT 1 FROM chat_turns WHERE vendor_id='v1'")


def H(): return {"Authorization": "Bearer secret"}


def test_endpoint_requires_the_dashboard_key(monkeypatch):
    monkeypatch.setenv("DASHBOARD_API_KEY", "secret")
    assert c.get("/admin/session-summaries", headers={"Authorization": "Bearer wrong"}).status_code == 401
    assert c.get("/admin/session-summaries").status_code == 401  # HTTPBearer's own "not authenticated"


def test_endpoint_returns_stored_summaries(monkeypatch):
    monkeypatch.setenv("DASHBOARD_API_KEY", "secret")
    summaries.record("v1", "hi", "hello")
    run("UPDATE chat_turns SET at = at - 7200")
    summaries.summarize_due(FakeClient(GOOD))
    body = c.get("/admin/session-summaries", headers=H()).json()
    assert body["summaries"][0]["summary"] == "Vendor asked about sales."
    assert body["summaries"][0]["message_count"] == 2
