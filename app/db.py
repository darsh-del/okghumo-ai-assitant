"""This app's OWN sqlite DB (never Okghumo's): vendor credentials, reminder tasks, inbox.

ponytail: sqlite file shared by the API and the scheduler container on ONE host. Move to Postgres
(+ SELECT ... FOR UPDATE SKIP LOCKED in scheduler.tick) before running more than one host.
"""
import os
import sqlite3
from contextlib import closing

SCHEMA = """
CREATE TABLE IF NOT EXISTS credentials(
  vendor_id TEXT PRIMARY KEY, token_enc BLOB NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS tasks(
  id INTEGER PRIMARY KEY AUTOINCREMENT, vendor_id TEXT NOT NULL, name TEXT NOT NULL,
  message TEXT NOT NULL, cron TEXT NOT NULL, tz TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'active', next_run_at TEXT NOT NULL, last_run_at TEXT,
  created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS tasks_due ON tasks(status, next_run_at);
CREATE TABLE IF NOT EXISTS inbox(
  id INTEGER PRIMARY KEY AUTOINCREMENT, vendor_id TEXT NOT NULL, task_id INTEGER NOT NULL,
  scheduled_for TEXT NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL,
  read INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL,
  UNIQUE(task_id, scheduled_for));  -- idempotency: a restart can never fire the same run twice
CREATE TABLE IF NOT EXISTS wa_seen(id TEXT PRIMARY KEY, at REAL NOT NULL);  -- processed WhatsApp message ids
CREATE TABLE IF NOT EXISTS proposals(  -- chat-proposed schedule awaiting the vendor's YES (one per vendor)
  vendor_id TEXT PRIMARY KEY, payload TEXT NOT NULL, created_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS wa_account(  -- which OkGhumo account a WhatsApp number was last seen linked to
  phone TEXT PRIMARY KEY, account TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS chat_turns(  -- raw text, kept only until summarized (see app/summaries.py), then deleted
  id INTEGER PRIMARY KEY AUTOINCREMENT, vendor_id TEXT NOT NULL, session_id TEXT NOT NULL,
  role TEXT NOT NULL, content TEXT NOT NULL, at REAL NOT NULL, name TEXT, phone TEXT);
CREATE INDEX IF NOT EXISTS chat_turns_session ON chat_turns(session_id, at);
CREATE INDEX IF NOT EXISTS chat_turns_vendor ON chat_turns(vendor_id, at);
CREATE TABLE IF NOT EXISTS session_summaries(  -- for the dashboard's read-only feed; no raw transcript here
  session_id TEXT PRIMARY KEY, vendor_id TEXT NOT NULL, ended_at TEXT NOT NULL, summary TEXT NOT NULL,
  topics TEXT NOT NULL, questions_asked TEXT NOT NULL, outcome TEXT, sentiment TEXT,
  requires_followup INTEGER NOT NULL DEFAULT 0, had_unanswered_question INTEGER NOT NULL DEFAULT 0,
  message_count INTEGER NOT NULL, user_name TEXT, verified_phone TEXT, created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS session_summaries_ended ON session_summaries(ended_at);
CREATE TABLE IF NOT EXISTS summary_fails(session_id TEXT PRIMARY KEY, fails INTEGER NOT NULL DEFAULT 0);
"""

# columns added after first release: CREATE IF NOT EXISTS can't alter an existing prod table
MIGRATIONS = [
    ("tasks", "kind", "TEXT NOT NULL DEFAULT 'reminder'"),  # reminder | report (message = the question to answer)
    ("tasks", "role", "TEXT"),                               # role at creation, re-checked on every run
    ("tasks", "fails", "INTEGER NOT NULL DEFAULT 0"),        # consecutive failed runs; auto-pause at 5
    ("inbox", "sent", "INTEGER NOT NULL DEFAULT 1"),         # WhatsApp rows start 0 until actually delivered
    ("tasks", "format", "TEXT NOT NULL DEFAULT 'text'"),     # reports only: text (short message) | pdf (analytics + charts)
    ("inbox", "pdf", "BLOB"),                                # the generated PDF for a pdf report (this app's own DB)
]


def connect() -> sqlite3.Connection:
    path = os.environ.get("DB_PATH", "data/app.db")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    c = sqlite3.connect(path, timeout=10, isolation_level=None)  # autocommit; explicit BEGIN where needed
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA journal_mode=WAL")
    c.executescript(SCHEMA)
    for table, col, ddl in MIGRATIONS:
        if col not in {r["name"] for r in c.execute(f"PRAGMA table_info({table})")}:
            try:
                c.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")
            except sqlite3.OperationalError:  # API and scheduler raced to add it
                pass
    return c


def run(sql: str, args: tuple = ()) -> list[sqlite3.Row]:
    with closing(connect()) as c:
        return c.execute(sql, args).fetchall()
