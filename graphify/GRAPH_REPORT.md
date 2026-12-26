# Graph Report - Okghumo Chatbot  (2026-12-26)

## Corpus Check
- 48 files · ~41,931 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 718 nodes · 1738 edges · 31 communities (30 shown, 1 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 28 edges (avg confidence: 0.62)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2f2f7c6b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_whatsapp.py
- main.py
- run
- test_schedules.py
- whatsapp.py
- test_polish.py
- test_bedrock_provider.py
- test_isolation.py
- scheduler.py
- pdfreport.py
- assistant.py
- B. API contract for the app team
- test_llm_provider.py
- ratelimit.py
- voice.py
- Scheduled Prompts ("Tasks") — Implementation Plan (draft v1, 2026-11-18)
- WhatsApp scheduled reports: go-live after Meta approves the template
- runner.py
- CLAUDE.md — Okghumo AI Assistant
- Scheduling — Status & Roadmap (2026-11-18)
- reports.py
- WhatsApp voice notes — Plan (draft v1, 2026-11-22)
- WhatsApp assistant: production workflow (draft v1, 2026-11-20)
- _chart
- Graphify — codebase knowledge graph
- Okghumo AI Assistant
- ungrounded
- How to log out of the Okghumo WhatsApp assistant
- deploy.sh

## God Nodes (most connected - your core abstractions)
1. `run()` - 96 edges
2. `post()` - 53 edges
3. `event()` - 35 edges
4. `said()` - 29 edges
5. `tick()` - 28 edges
6. `_answer()` - 27 edges
7. `get()` - 25 edges
8. `chat()` - 24 edges
9. `user()` - 23 edges
10. `proposed()` - 23 edges

## Surprising Connections (you probably didn't know these)
- `EchoModel` --uses--> `NoCredential`  [INFERRED]
  tests/test_isolation.py → app/credentials.py
- `Fake` --uses--> `NoCredential`  [INFERRED]
  tests/test_schedules.py → app/credentials.py
- `Seq` --uses--> `NoCredential`  [INFERRED]
  tests/test_schedules.py → app/credentials.py
- `test_log_injection_is_neutralised()` --calls--> `event()`  [EXTRACTED]
  tests/test_polish.py → app/logs.py
- `test_every_role_is_read_only()` --calls--> `mcp_toolset()`  [EXTRACTED]
  tests/test_chat.py → app/rbac.py

## Import Cycles
- None detected.

## Communities (31 total, 1 thin omitted)

### Community 0 - "test_whatsapp.py"
Cohesion: 0.07
Nodes (63): docs(), _due_task(), env(), FakeClient, post(), propose_via_wa(), fixture, parametrize (+55 more)

### Community 1 - "main.py"
Cohesion: 0.06
Nodes (58): get_client(), bearer_key(), current_user(), Static shared-secret auth for one dashboard-facing endpoint (not a vendor…, Verified claims. `sub` (vendor id) is mandatory: identity is never taken from a…, delete(), _f(), NoCredential (+50 more)

### Community 2 - "run"
Cohesion: 0.06
Nodes (55): run(), esc(), kv(), mask_id(), Logging for the whole app: structured `event=name key=value` lines, safe…, Make any string single-line and printable: CR/LF/TAB and other control…, Vendor / session / task owner ids: keep just enough to correlate (first 2 +…, `a=1 b="two words"`: values escaped, strings with spaces/quotes JSON-quoted.… (+47 more)

### Community 3 - "test_schedules.py"
Cohesion: 0.12
Nodes (57): bot(), chat(), Fake, fire(), gen(), hdr(), make_pdf_report(), make_report() (+49 more)

### Community 4 - "whatsapp.py"
Cohesion: 0.08
Nodes (60): get(), event(), mask_phone(), account_id(), allow(), _ambient_react(), _answer(), BadCode (+52 more)

### Community 5 - "test_polish.py"
Cohesion: 0.07
Nodes (40): check(), classify(), Cheap, model-free front door: off-topic, abusive or oversized messages get a…, (reason, polite canned reply in the vendor's language) if the LATEST user…, Cap what we send upstream: last MAX_HISTORY messages, each cut to…, trim(), detect(), Tiny language sniffing so canned replies can match the vendor: English, Hindi… (+32 more)

### Community 6 - "test_bedrock_provider.py"
Cohesion: 0.11
Nodes (34): call_tool(), _call_tool_async(), list_tools(), _list_tools_async(), MCPUnavailable, Exception, Client-side access to the Okghumo MCP server (read-only tools only).…, Could not reach the Okghumo MCP server at all (no tool schemas, no cached ones… (+26 more)

### Community 7 - "test_isolation.py"
Cohesion: 0.14
Nodes (35): tick(), acct(), add(), clean(), due_of(), EchoModel, H(), inbox_of() (+27 more)

### Community 8 - "scheduler.py"
Cohesion: 0.10
Nodes (30): connect(), This app's OWN sqlite DB (never Okghumo's): vendor credentials, reminder tasks,…, Idempotent. Call once at process start (API and scheduler)., setup(), main(), datetime, Scheduler process: `python -m app.scheduler`. Run EXACTLY ONE instance (see…, _ask() (+22 more)

### Community 9 - "pdfreport.py"
Cohesion: 0.15
Nodes (20): BadSpec, _first_object(), generate(), _num(), _page(), parse(), Scheduled-report PDF. The model returns a JSON SPEC built from tool data; this…, Model text -> clean spec. BadSpec if it is not JSON or has nothing worth… (+12 more)

### Community 10 - "assistant.py"
Cohesion: 0.17
Nodes (13): ask(), _dump(), _OkghumoTools, The one place that calls the model. Shared by POST /chat, the WhatsApp worker…, This role's allowed Okghumo MCP tools, called client-side (app/mcp_client.py).…, KeyError if the role is unknown (deny by default). The caller supplies THIS…, Anthropic MCP-connector result blocks only (`mcp_tool_result`); client tool…, _text_of() (+5 more)

### Community 11 - "B. API contract for the app team"
Cohesion: 0.12
Nodes (16): A. Recommendation: the app calls us directly with the vendor's own OkGhumo token, Already done and tested in this repo, Authentication, B. API contract for the app team, Build order, C. Questions the OkGhumo backend team must answer (these block the build), `/chat` response, D. How one vendor can never see another vendor's data (+8 more)

### Community 12 - "test_llm_provider.py"
Cohesion: 0.14
Nodes (7): model_for(), kind: 'chat' (the live /chat, WhatsApp and scheduled-text-report model) or…, fixture, app/config.py (provider switch) and app/mcp_client.py (client-side Okghumo MCP…, _reset_schema_cache(), test_model_for_anthropic_defaults_and_overrides(), test_model_for_bedrock_requires_explicit_chat_model()

### Community 13 - "ratelimit.py"
Cohesion: 0.19
Nodes (13): enforce(), enforce_chat(), enforce_credentials(), _env(), hit(), In-memory sliding-window rate limiter (one process). Cheap protection for the…, rules = [(label, max, seconds)]. Raises 429 + Retry-After on the first window…, Per vendor (burst + hourly) and one global ceiling on /chat so a flood can't… (+5 more)

### Community 14 - "voice.py"
Cohesion: 0.20
Nodes (13): enabled(), fetch(), get_text(), ogg_seconds(), Exception, WhatsApp voice notes -> text. Meta media download + a speech-to-text call…, kind: too_long | empty | failed, Length of an Ogg/Opus voice note: the last page's granule position counts 48… (+5 more)

### Community 15 - "Scheduled Prompts ("Tasks") — Implementation Plan (draft v1, 2026-11-18)"
Cohesion: 0.14
Nodes (13): 10. Open questions (owner / OkGhumo backend), 1. Is it possible? Yes — but one blocker decides the design, 2. What research says (sources at bottom), 3. Product behaviour, 4. Architecture, 5. API surface, 6. Security rules (extend CLAUDE.md before coding), 7. Cost sketch (+5 more)

### Community 16 - "WhatsApp scheduled reports: go-live after Meta approves the template"
Cohesion: 0.15
Nodes (12): Automatic deploys (GitHub Actions), Costs and limits to know, Current state, Deploying future code changes (git on the server), Kill switches (edit ~/chat.env, then `cd ~/okghumo && docker compose up -d`), Rollback, Step 1: confirm approval, Step 2: add three lines to the server's chat.env (+4 more)

### Community 17 - "runner.py"
Cohesion: 0.23
Nodes (10): The one place that knows which LLM provider is live. Flip LLM_PROVIDER and…, Failed, _generate(), Exception, Runs one scheduled REPORT: the saved question is answered with the same read-…, Carries the vendor-facing message. silent = the owner's link is gone: pause and…, (inbox text, pdf bytes or None). A pdf report's text is a short summary; the…, Fill the placeholder inbox row. Never raises (a worker thread has nobody to… (+2 more)

### Community 18 - "CLAUDE.md — Okghumo AI Assistant"
Cohesion: 0.17
Nodes (11): Auth (verified 2026-11-11), CLAUDE.md — Okghumo AI Assistant, Client-side MCP facts (why app/mcp_client.py exists; applies only when LLM_PROVIDER=bedrock, verified Dec 2026), Commands, Git workflow & pushing (from GITHUB_PUSH_INSTRUCTIONS.md — read it before ANY push), Graphify: run it EVERY time you change code, 🔒 HARD RULE: the Okghumo MCP is READ-ONLY. Never write to it., Layout (+3 more)

### Community 19 - "Scheduling — Status & Roadmap (2026-11-18)"
Cohesion: 0.17
Nodes (11): Known limits of what's built (be honest), Open questions (owner), Phase 0b — OkGhumo-issued delegated credential (blocker for Phase 2), Phase 2 — Scheduled reports (in-app), Phase 3 — Email delivery, Phase 4 — WhatsApp delivery, Phase 5 — Hardening, Scheduling — Status & Roadmap (2026-11-18) (+3 more)

### Community 20 - "reports.py"
Cohesion: 0.22
Nodes (7): Combo, Several per-request tool handlers (each with `.tools` schemas and `.call(name,…, for_vendor(), OnDemand, On-demand PDF reports in chat: "give me a detailed report on last month" -> the…, Per-request tool handler (plugs into assistant.ask(extra=...)). `.pdf` =…, test_on_demand_whatsapp_vendor_gets_file_object_but_nothing_stored()

### Community 21 - "WhatsApp voice notes — Plan (draft v1, 2026-11-22)"
Cohesion: 0.18
Nodes (10): 1. The idea in one paragraph, 2. Workflow (what happens, step by step), 3. Code changes (small, all in the WhatsApp layer), 4. Safety rules (must hold), 5. Speech-to-text options (the one real decision), 6. Tests (one file, no real network), 7. Build order, 8. Not in v1 (add when asked) (+2 more)

### Community 22 - "WhatsApp assistant: production workflow (draft v1, 2026-11-20)"
Cohesion: 0.20
Nodes (9): 1. The idea in one paragraph, 2. Linking flow (do this once per vendor), 3. Everyday chat flow, 4. Production decisions (opinionated), 5. Failure cases to design for, 6. Build order, 7. What OkGhumo must provide, Sources (+1 more)

### Community 23 - "_chart"
Cohesion: 0.33
Nodes (7): _chart(), _inr(), 12345678 -> 1,23,45,678 (Indian grouping, as the vendors' own figures are…, Quiet axes: grey lines, muted small labels, light gridlines, thousands grouping…, _soften(), Drawing, test_pdf_indian_number_grouping_for_chart_values()

### Community 24 - "Graphify — codebase knowledge graph"
Cohesion: 0.29
Nodes (6): Contents, Graphify — codebase knowledge graph, Notes, Query the graph, Refresh after code changes (no LLM, no API cost), Tool location

### Community 25 - "Okghumo AI Assistant"
Cohesion: 0.33
Nodes (5): Agent Console (dashboard), How it works, Okghumo AI Assistant, Run, TODO

### Community 26 - "ungrounded"
Cohesion: 0.40
Nodes (5): _numbers(), Numbers of 3+ digits (amounts, counts), commas removed, trailing .0 dropped;…, How many big numbers in `reply` appear in no tool result. A LOG-ONLY signal…, ungrounded(), test_ungrounded_numbers_counts_only_missing_amounts()

### Community 27 - "How to log out of the Okghumo WhatsApp assistant"
Cohesion: 0.40
Nodes (4): How to log out of the Okghumo WhatsApp assistant, Log back in, Log out, What happens

## Knowledge Gaps
- **84 isolated node(s):** `deploy.sh script`, `Graphify: run it EVERY time you change code`, `Commands`, `Layout`, `🔒 HARD RULE: the Okghumo MCP is READ-ONLY. Never write to it.` (+79 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `run()` connect `run` to `test_whatsapp.py`, `main.py`, `test_schedules.py`, `whatsapp.py`, `test_isolation.py`, `scheduler.py`, `runner.py`, `reports.py`?**
  _High betweenness centrality (0.135) - this node is a cross-community bridge._
- **Why does `event()` connect `whatsapp.py` to `main.py`, `run`, `test_polish.py`, `test_bedrock_provider.py`, `test_isolation.py`, `scheduler.py`, `pdfreport.py`, `assistant.py`, `ratelimit.py`, `runner.py`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Why does `NoCredential` connect `main.py` to `runner.py`, `test_schedules.py`, `whatsapp.py`, `test_isolation.py`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **What connects `deploy.sh script`, `Graphify: run it EVERY time you change code`, `Commands` to the rest of the system?**
  _84 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_whatsapp.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06692242114236999 - nodes in this community are weakly interconnected._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.055178652193577565 - nodes in this community are weakly interconnected._
- **Should `run` be split into smaller, more focused modules?**
  _Cohesion score 0.05827505827505827 - nodes in this community are weakly interconnected._