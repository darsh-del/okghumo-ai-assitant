# Graph Report - Okghumo Chatbot  (2026-12-18)

## Corpus Check
- 44 files · ~38,793 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 655 nodes · 1608 edges · 25 communities (24 shown, 1 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 27 edges (avg confidence: 0.62)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9c73d8b2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_whatsapp.py
- test_schedules.py
- whatsapp.py
- run
- runner.py
- main.py
- test_polish.py
- tasks.py
- test_isolation.py
- assistant.py
- B. API contract for the app team
- Scheduling
- voice.py
- Scheduled Prompts ("Tasks") — Implementation Plan (draft v1, 2026-11-18)
- WhatsApp scheduled reports: go-live after Meta approves the template
- CLAUDE.md — Okghumo AI Assistant
- Scheduling — Status & Roadmap (2026-11-18)
- WhatsApp voice notes — Plan (draft v1, 2026-11-22)
- WhatsApp assistant: production workflow (draft v1, 2026-11-20)
- Graphify — codebase knowledge graph
- Okghumo AI Assistant
- How to log out of the Okghumo WhatsApp assistant
- deploy.sh

## God Nodes (most connected - your core abstractions)
1. `run()` - 96 edges
2. `post()` - 53 edges
3. `event()` - 33 edges
4. `said()` - 29 edges
5. `tick()` - 28 edges
6. `_answer()` - 27 edges
7. `get()` - 25 edges
8. `chat()` - 24 edges
9. `user()` - 23 edges
10. `proposed()` - 23 edges

## Surprising Connections (you probably didn't know these)
- `_text_of()` --indirect_call--> `text()`  [INFERRED]
  app/assistant.py → tests/test_schedules.py
- `test_chat_without_credential_is_409_and_no_model_call()` --indirect_call--> `get_client()`  [INFERRED]
  tests/test_tasks.py → app/assistant.py
- `EchoModel` --uses--> `NoCredential`  [INFERRED]
  tests/test_isolation.py → app/credentials.py
- `FakeClient` --uses--> `NoCredential`  [INFERRED]
  tests/test_partner_chat.py → app/credentials.py
- `Fake` --uses--> `NoCredential`  [INFERRED]
  tests/test_schedules.py → app/credentials.py

## Import Cycles
- None detected.

## Communities (25 total, 1 thin omitted)

### Community 0 - "test_whatsapp.py"
Cohesion: 0.07
Nodes (63): docs(), _due_task(), env(), FakeClient, post(), propose_via_wa(), fixture, parametrize (+55 more)

### Community 1 - "test_schedules.py"
Cohesion: 0.11
Nodes (59): bot(), chat(), Fake, fire(), gen(), hdr(), make_pdf_report(), make_report() (+51 more)

### Community 2 - "whatsapp.py"
Cohesion: 0.08
Nodes (60): get(), event(), mask_phone(), account_id(), allow(), _ambient_react(), _answer(), BadCode (+52 more)

### Community 3 - "run"
Cohesion: 0.07
Nodes (47): connect(), This app's OWN sqlite DB (never Okghumo's): vendor credentials, reminder tasks,…, run(), main(), datetime, Scheduler process: `python -m app.scheduler`. Run EXACTLY ONE instance (see…, _ask(), _clamp() (+39 more)

### Community 4 - "runner.py"
Cohesion: 0.06
Nodes (47): BadSpec, _chart(), _first_object(), generate(), _inr(), _num(), _page(), parse() (+39 more)

### Community 5 - "main.py"
Cohesion: 0.06
Nodes (48): bearer_key(), current_user(), Static shared-secret auth for one dashboard-facing endpoint (not a vendor…, Verified claims. `sub` (vendor id) is mandatory: identity is never taken from a…, delete(), _f(), NoCredential, put() (+40 more)

### Community 6 - "test_polish.py"
Cohesion: 0.07
Nodes (39): check(), classify(), Cheap, model-free front door: off-topic, abusive or oversized messages get a…, (reason, polite canned reply in the vendor's language) if the LATEST user…, Cap what we send upstream: last MAX_HISTORY messages, each cut to…, trim(), detect(), Tiny language sniffing so canned replies can match the vendor: English, Hindi… (+31 more)

### Community 7 - "tasks.py"
Cohesion: 0.08
Nodes (39): esc(), kv(), mask_id(), Logging for the whole app: structured `event=name key=value` lines, safe…, Make any string single-line and printable: CR/LF/TAB and other control…, Vendor / session / task owner ids: keep just enough to correlate (first 2 +…, `a=1 b="two words"`: values escaped, strings with spaces/quotes JSON-quoted.…, Idempotent. Call once at process start (API and scheduler). (+31 more)

### Community 8 - "test_isolation.py"
Cohesion: 0.14
Nodes (35): tick(), acct(), add(), clean(), due_of(), EchoModel, H(), inbox_of() (+27 more)

### Community 9 - "assistant.py"
Cohesion: 0.14
Nodes (21): Anthropic, ask(), _dump(), get_client(), _numbers(), The one place that calls the model. Shared by POST /chat, the WhatsApp worker…, Numbers of 3+ digits (amounts, counts), commas removed, trailing .0 dropped;…, How many big numbers in `reply` appear in no tool result. A LOG-ONLY signal… (+13 more)

### Community 10 - "B. API contract for the app team"
Cohesion: 0.12
Nodes (16): A. Recommendation: the app calls us directly with the vendor's own OkGhumo token, Already done and tested in this repo, Authentication, B. API contract for the app team, Build order, C. Questions the OkGhumo backend team must answer (these block the build), `/chat` response, D. How one vendor can never see another vendor's data (+8 more)

### Community 11 - "Scheduling"
Cohesion: 0.21
Nodes (8): _clean(), for_vendor(), Per-request tool handler. `.tools`/`.call` plug into assistant.ask(extra=...)., Append the canonical confirmation (only code writes MARK) after stripping any…, Validate model-supplied input into a proposal payload; ValueError carries a…, Scheduling, test_garbage_tool_input_and_unknown_tool(), ValueError

### Community 12 - "voice.py"
Cohesion: 0.20
Nodes (13): enabled(), fetch(), get_text(), ogg_seconds(), Exception, WhatsApp voice notes -> text. Meta media download + a speech-to-text call…, kind: too_long | empty | failed, Length of an Ogg/Opus voice note: the last page's granule position counts 48… (+5 more)

### Community 13 - "Scheduled Prompts ("Tasks") — Implementation Plan (draft v1, 2026-11-18)"
Cohesion: 0.14
Nodes (13): 10. Open questions (owner / OkGhumo backend), 1. Is it possible? Yes — but one blocker decides the design, 2. What research says (sources at bottom), 3. Product behaviour, 4. Architecture, 5. API surface, 6. Security rules (extend CLAUDE.md before coding), 7. Cost sketch (+5 more)

### Community 14 - "WhatsApp scheduled reports: go-live after Meta approves the template"
Cohesion: 0.15
Nodes (12): Automatic deploys (GitHub Actions), Costs and limits to know, Current state, Deploying future code changes (git on the server), Kill switches (edit ~/chat.env, then `cd ~/okghumo && docker compose up -d`), Rollback, Step 1: confirm approval, Step 2: add three lines to the server's chat.env (+4 more)

### Community 15 - "CLAUDE.md — Okghumo AI Assistant"
Cohesion: 0.17
Nodes (11): Auth (verified 2026-11-11), CLAUDE.md — Okghumo AI Assistant, Commands, Git workflow & pushing (from GITHUB_PUSH_INSTRUCTIONS.md — read it before ANY push), Graphify: run it EVERY time you change code, 🔒 HARD RULE: the Okghumo MCP is READ-ONLY. Never write to it., Layout, MCP connector facts (verified against Anthropic docs, Nov 2026) (+3 more)

### Community 16 - "Scheduling — Status & Roadmap (2026-11-18)"
Cohesion: 0.17
Nodes (11): Known limits of what's built (be honest), Open questions (owner), Phase 0b — OkGhumo-issued delegated credential (blocker for Phase 2), Phase 2 — Scheduled reports (in-app), Phase 3 — Email delivery, Phase 4 — WhatsApp delivery, Phase 5 — Hardening, Scheduling — Status & Roadmap (2026-11-18) (+3 more)

### Community 17 - "WhatsApp voice notes — Plan (draft v1, 2026-11-22)"
Cohesion: 0.18
Nodes (10): 1. The idea in one paragraph, 2. Workflow (what happens, step by step), 3. Code changes (small, all in the WhatsApp layer), 4. Safety rules (must hold), 5. Speech-to-text options (the one real decision), 6. Tests (one file, no real network), 7. Build order, 8. Not in v1 (add when asked) (+2 more)

### Community 18 - "WhatsApp assistant: production workflow (draft v1, 2026-11-20)"
Cohesion: 0.20
Nodes (9): 1. The idea in one paragraph, 2. Linking flow (do this once per vendor), 3. Everyday chat flow, 4. Production decisions (opinionated), 5. Failure cases to design for, 6. Build order, 7. What OkGhumo must provide, Sources (+1 more)

### Community 19 - "Graphify — codebase knowledge graph"
Cohesion: 0.29
Nodes (6): Contents, Graphify — codebase knowledge graph, Notes, Query the graph, Refresh after code changes (no LLM, no API cost), Tool location

### Community 20 - "Okghumo AI Assistant"
Cohesion: 0.33
Nodes (5): Agent Console (dashboard), How it works, Okghumo AI Assistant, Run, TODO

### Community 21 - "How to log out of the Okghumo WhatsApp assistant"
Cohesion: 0.40
Nodes (4): How to log out of the Okghumo WhatsApp assistant, Log back in, Log out, What happens

## Knowledge Gaps
- **84 isolated node(s):** `deploy.sh script`, `Graphify: run it EVERY time you change code`, `Commands`, `Layout`, `🔒 HARD RULE: the Okghumo MCP is READ-ONLY. Never write to it.` (+79 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `run()` connect `run` to `test_whatsapp.py`, `test_schedules.py`, `whatsapp.py`, `runner.py`, `main.py`, `tasks.py`, `test_isolation.py`, `assistant.py`, `Scheduling`?**
  _High betweenness centrality (0.153) - this node is a cross-community bridge._
- **Why does `event()` connect `whatsapp.py` to `run`, `runner.py`, `main.py`, `test_polish.py`, `tasks.py`, `test_isolation.py`, `assistant.py`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Why does `NoCredential` connect `main.py` to `test_schedules.py`, `whatsapp.py`, `runner.py`, `test_isolation.py`, `assistant.py`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **What connects `deploy.sh script`, `Graphify: run it EVERY time you change code`, `Commands` to the rest of the system?**
  _84 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_whatsapp.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06692242114236999 - nodes in this community are weakly interconnected._
- **Should `test_schedules.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11359126984126984 - nodes in this community are weakly interconnected._
- **Should `whatsapp.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08360655737704918 - nodes in this community are weakly interconnected._