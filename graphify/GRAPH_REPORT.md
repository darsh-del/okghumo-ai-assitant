# Graph Report - Dashboard  (2026-11-29)

## Corpus Check
- 48 files · ~40,647 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 718 nodes · 1729 edges · 34 communities (33 shown, 1 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 32 edges (avg confidence: 0.57)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8b78b384`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_whatsapp.py
- test_schedules.py
- run
- whatsapp.py
- get
- test_polish.py
- test_isolation.py
- pdfreport.py
- main.js
- chat
- B. API contract for the app team
- test_dashboard.py
- voice.py
- Scheduling
- Scheduled Prompts ("Tasks") — Implementation Plan (draft v1, 2026-11-18)
- test_tasks.py
- assistant.py
- ratelimit.py
- CLAUDE.md — Okghumo AI Assistant + Agent Console
- WhatsApp scheduled reports: go-live after Meta approves the template
- credentials.py
- Scheduling — Status & Roadmap (2026-11-18)
- runner.py
- WhatsApp voice notes — Plan (draft v1, 2026-11-22)
- package.json
- WhatsApp assistant: production workflow (draft v1, 2026-11-20)
- main.py
- Graphify — codebase knowledge graph
- Okghumo AI Assistant
- How to log out of the Okghumo WhatsApp assistant
- access_log
- deploy.sh

## God Nodes (most connected - your core abstractions)
1. `run()` - 102 edges
2. `post()` - 64 edges
3. `get()` - 40 edges
4. `event()` - 33 edges
5. `tick()` - 28 edges
6. `said()` - 28 edges
7. `_answer()` - 26 edges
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
- `Fake` --uses--> `NoCredential`  [INFERRED]
  tests/test_schedules.py → app/credentials.py
- `Seq` --uses--> `NoCredential`  [INFERRED]
  tests/test_schedules.py → app/credentials.py

## Import Cycles
- None detected.

## Communities (34 total, 1 thin omitted)

### Community 0 - "test_whatsapp.py"
Cohesion: 0.07
Nodes (60): docs(), _due_task(), env(), FakeClient, post(), propose_via_wa(), fixture, parametrize (+52 more)

### Community 1 - "test_schedules.py"
Cohesion: 0.11
Nodes (59): bot(), chat(), Fake, fire(), gen(), hdr(), make_pdf_report(), make_report() (+51 more)

### Community 2 - "run"
Cohesion: 0.06
Nodes (54): current_user(), Verified claims. `sub` (vendor id) is mandatory: identity is never taken from a…, delete(), del_offer(), connect(), This app's OWN sqlite DB (never Okghumo's): vendor credentials, reminder tasks,…, run(), esc() (+46 more)

### Community 3 - "whatsapp.py"
Cohesion: 0.08
Nodes (60): event(), mask_phone(), account_id(), allow(), _ambient_react(), _answer(), BadCode, bind() (+52 more)

### Community 4 - "get"
Cohesion: 0.06
Nodes (52): get(), activity(), add_offer(), agents(), ask(), AskIn, campaigns(), conversation() (+44 more)

### Community 5 - "test_polish.py"
Cohesion: 0.07
Nodes (39): check(), classify(), Cheap, model-free front door: off-topic, abusive or oversized messages get a…, (reason, polite canned reply in the vendor's language) if the LATEST user…, Cap what we send upstream: last MAX_HISTORY messages, each cut to…, trim(), detect(), Tiny language sniffing so canned replies can match the vendor: English, Hindi… (+31 more)

### Community 6 - "test_isolation.py"
Cohesion: 0.13
Nodes (38): datetime, tick(), _remember(), acct(), add(), clean(), due_of(), EchoModel (+30 more)

### Community 7 - "pdfreport.py"
Cohesion: 0.11
Nodes (27): BadSpec, _chart(), _first_object(), generate(), _inr(), _num(), _page(), parse() (+19 more)

### Community 8 - "main.js"
Cohesion: 0.25
Nodes (24): ago(), api(), app, can(), esc(), I, inr(), loginPage() (+16 more)

### Community 9 - "chat"
Cohesion: 0.13
Nodes (13): chat(), mcp_toolset(), Role -> allowed Okghumo MCP tools. READ-ONLY BY DESIGN (see CLAUDE.md). Deny by…, Build the mcp_toolset for a role. Raises KeyError for unknown roles (deny by…, Combo, for_vendor(), OnDemand, On-demand PDF reports in chat: "give me a detailed report on last month" -> the… (+5 more)

### Community 10 - "B. API contract for the app team"
Cohesion: 0.12
Nodes (16): A. Recommendation: the app calls us directly with the vendor's own OkGhumo token, Already done and tested in this repo, Authentication, B. API contract for the app team, Build order, C. Questions the OkGhumo backend team must answer (these block the build), `/chat` response, D. How one vendor can never see another vendor's data (+8 more)

### Community 11 - "test_dashboard.py"
Cohesion: 0.24
Nodes (15): client(), login(), make_user(), fixture, seed(), test_dashboard_token_is_not_a_vendor_token_and_vice_versa(), test_lockout_after_5_failures(), test_login_by_email_or_username_and_wrong_password() (+7 more)

### Community 12 - "voice.py"
Cohesion: 0.20
Nodes (13): enabled(), fetch(), get_text(), ogg_seconds(), Exception, WhatsApp voice notes -> text. Meta media download + a speech-to-text call…, kind: too_long | empty | failed, Length of an Ogg/Opus voice note: the last page's granule position counts 48… (+5 more)

### Community 13 - "Scheduling"
Cohesion: 0.23
Nodes (7): _clean(), Per-request tool handler. `.tools`/`.call` plug into assistant.ask(extra=...)., Append the canonical confirmation (only code writes MARK) after stripping any…, Validate model-supplied input into a proposal payload; ValueError carries a…, Scheduling, test_garbage_tool_input_and_unknown_tool(), ValueError

### Community 14 - "Scheduled Prompts ("Tasks") — Implementation Plan (draft v1, 2026-11-18)"
Cohesion: 0.14
Nodes (13): 10. Open questions (owner / OkGhumo backend), 1. Is it possible? Yes — but one blocker decides the design, 2. What research says (sources at bottom), 3. Product behaviour, 4. Architecture, 5. API surface, 6. Security rules (extend CLAUDE.md before coding), 7. Cost sketch (+5 more)

### Community 15 - "test_tasks.py"
Cohesion: 0.24
Nodes (12): clean(), h(), fixture, test_bad_schedules_rejected(), test_catch_up_fires_once_and_paused_never(), test_chat_without_credential_is_409_and_no_model_call(), test_credentials_are_per_vendor_and_encrypted(), test_rejected_credential_not_stored() (+4 more)

### Community 16 - "assistant.py"
Cohesion: 0.21
Nodes (12): Anthropic, ask(), _dump(), get_client(), _numbers(), The one place that calls the model. Shared by POST /chat, the WhatsApp worker…, Numbers of 3+ digits (amounts, counts), commas removed, trailing .0 dropped;…, How many big numbers in `reply` appear in no tool result. A LOG-ONLY signal… (+4 more)

### Community 17 - "ratelimit.py"
Cohesion: 0.22
Nodes (11): enforce(), enforce_chat(), enforce_credentials(), _env(), hit(), In-memory sliding-window rate limiter (one process). Cheap protection for the…, rules = [(label, max, seconds)]. Raises 429 + Retry-After on the first window…, Per vendor (burst + hourly) and one global ceiling on /chat so a flood can't… (+3 more)

### Community 18 - "CLAUDE.md — Okghumo AI Assistant + Agent Console"
Cohesion: 0.15
Nodes (12): Agent Console: what we are building, Auth (verified 2026-11-11), CLAUDE.md — Okghumo AI Assistant + Agent Console, Commands, Git workflow & pushing (from GITHUB_PUSH_INSTRUCTIONS.md — read it before ANY push), Graphify: run it EVERY time you change code, 🔒 HARD RULE: the Okghumo MCP is READ-ONLY. Never write to it., Layout (+4 more)

### Community 19 - "WhatsApp scheduled reports: go-live after Meta approves the template"
Cohesion: 0.15
Nodes (12): Automatic deploys (GitHub Actions), Costs and limits to know, Current state, Deploying future code changes (git on the server), Kill switches (edit ~/chat.env, then `cd ~/okghumo && docker compose up -d`), Rollback, Step 1: confirm approval, Step 2: add three lines to the server's chat.env (+4 more)

### Community 20 - "credentials.py"
Cohesion: 0.23
Nodes (10): _f(), put(), Per-vendor OkGhumo credential store (Fernet-encrypted at rest; key in…, _exchange(), mcp_token(), Exchange a vendor's OkGhumo login token for the 15-minute MCP access token…, Raises credentials.NoCredential (no stored credential) or httpx.HTTPError…, Validate by exchanging first (bad token -> httpx.HTTPError, nothing stored),… (+2 more)

### Community 21 - "Scheduling — Status & Roadmap (2026-11-18)"
Cohesion: 0.17
Nodes (11): Known limits of what's built (be honest), Open questions (owner), Phase 0b — OkGhumo-issued delegated credential (blocker for Phase 2), Phase 2 — Scheduled reports (in-app), Phase 3 — Email delivery, Phase 4 — WhatsApp delivery, Phase 5 — Hardening, Scheduling — Status & Roadmap (2026-11-18) (+3 more)

### Community 22 - "runner.py"
Cohesion: 0.25
Nodes (10): Failed, _generate(), Exception, Runs one scheduled REPORT: the saved question is answered with the same read-…, Carries the vendor-facing message. silent = the owner's link is gone: pause and…, (inbox text, pdf bytes or None). A pdf report's text is a short summary; the…, Fill the placeholder inbox row. Never raises (a worker thread has nobody to…, run_report() (+2 more)

### Community 23 - "WhatsApp voice notes — Plan (draft v1, 2026-11-22)"
Cohesion: 0.18
Nodes (10): 1. The idea in one paragraph, 2. Workflow (what happens, step by step), 3. Code changes (small, all in the WhatsApp layer), 4. Safety rules (must hold), 5. Speech-to-text options (the one real decision), 6. Tests (one file, no real network), 7. Build order, 8. Not in v1 (add when asked) (+2 more)

### Community 24 - "package.json"
Cohesion: 0.20
Nodes (9): devDependencies, vite, name, private, scripts, build, dev, type (+1 more)

### Community 25 - "WhatsApp assistant: production workflow (draft v1, 2026-11-20)"
Cohesion: 0.20
Nodes (9): 1. The idea in one paragraph, 2. Linking flow (do this once per vendor), 3. Everyday chat flow, 4. Production decisions (opinionated), 5. Failure cases to design for, 6. Build order, 7. What OkGhumo must provide, Sources (+1 more)

### Community 26 - "main.py"
Cohesion: 0.39
Nodes (8): NoCredential, ChatIn, CredentialIn, health(), Msg, put_credential(), BaseModel, KeyError

### Community 27 - "Graphify — codebase knowledge graph"
Cohesion: 0.29
Nodes (6): Contents, Graphify — codebase knowledge graph, Notes, Query the graph, Refresh after code changes (no LLM, no API cost), Tool location

### Community 28 - "Okghumo AI Assistant"
Cohesion: 0.33
Nodes (5): Agent Console (dashboard), How it works, Okghumo AI Assistant, Run, TODO

### Community 29 - "How to log out of the Okghumo WhatsApp assistant"
Cohesion: 0.40
Nodes (4): How to log out of the Okghumo WhatsApp assistant, Log back in, Log out, What happens

### Community 30 - "access_log"
Cohesion: 0.50
Nodes (4): access_log(), Request, One line per request: id, method, path (never the query string), status,…, middleware

## Knowledge Gaps
- **94 isolated node(s):** `deploy.sh script`, `name`, `private`, `type`, `dev` (+89 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `run()` connect `run` to `test_whatsapp.py`, `test_schedules.py`, `whatsapp.py`, `get`, `test_isolation.py`, `chat`, `test_dashboard.py`, `Scheduling`, `test_tasks.py`, `credentials.py`, `runner.py`?**
  _High betweenness centrality (0.163) - this node is a cross-community bridge._
- **Why does `get()` connect `get` to `run`, `whatsapp.py`, `chat`, `test_tasks.py`, `credentials.py`, `main.py`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Why does `post()` connect `test_whatsapp.py` to `run`, `whatsapp.py`, `get`, `test_isolation.py`, `chat`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **What connects `deploy.sh script`, `name`, `private` to the rest of the system?**
  _94 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_whatsapp.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07086247086247087 - nodes in this community are weakly interconnected._
- **Should `test_schedules.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1130952380952381 - nodes in this community are weakly interconnected._
- **Should `run` be split into smaller, more focused modules?**
  _Cohesion score 0.06448087431693988 - nodes in this community are weakly interconnected._