"""The one place that knows which LLM provider is live. Flip LLM_PROVIDER and restart to move the model
calls in app/assistant.py from the direct Anthropic API to Claude on Amazon Bedrock. Everything else
(tool-calling, the read-only Okghumo allowlist, scheduling, reports) is provider-agnostic: see
app/mcp_client.py for why that had to be true (Bedrock has no Anthropic MCP connector).

Voice transcription (app/voice.py) and any future Anthropic web_search tool are NOT covered by this
switch: keep those on their current provider regardless of LLM_PROVIDER (OpenAI STT; Anthropic-only
web search, since Bedrock either lacks it or prices it higher).
"""
import os

PROVIDERS = ("anthropic", "bedrock")
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "anthropic").strip().lower()

if LLM_PROVIDER not in PROVIDERS:
    raise RuntimeError(f"LLM_PROVIDER must be one of {PROVIDERS}, got {LLM_PROVIDER!r}")


def model_for(kind: str) -> str:
    """kind: 'chat' (the live /chat, WhatsApp and scheduled-text-report model) or 'report' (the PDF/text
    report model override, falls back to 'chat' if unset). Bedrock has no safe cross-account default
    model id, so BEDROCK_CHAT_MODEL must be set explicitly when LLM_PROVIDER=bedrock."""
    if LLM_PROVIDER == "bedrock":
        if kind == "report":
            return os.environ.get("BEDROCK_REPORT_MODEL") or model_for("chat")
        return os.environ["BEDROCK_CHAT_MODEL"]
    if kind == "report":
        return os.environ.get("REPORT_MODEL") or model_for("chat")
    return os.environ.get("CHAT_MODEL", "claude-opus-5-5")
