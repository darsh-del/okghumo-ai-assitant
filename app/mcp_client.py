"""Client-side access to the Okghumo MCP server (read-only tools only).

Anthropic's MCP connector (the old `mcp_servers` request field) lets Anthropic's own servers call an MCP
server for you. Amazon Bedrock has no such feature, so a tool-calling app that must work on either
provider (app/config.py) has to speak MCP itself: list the allowed tools' schemas, hand them to the model
as ordinary client tools, and when the model asks for one, call the Okghumo MCP server here and feed the
result back. This module is that MCP client. It is the ONLY code in this repo that opens a network
connection to the Okghumo MCP server; everything above it (app/assistant.py) just sees tool_name -> text.

Tool-name filtering (the "only these 9 read-only tools, never `authenticate`" rule) still lives in
app/rbac.py and is enforced by the caller (assistant.py) before any name from here ever reaches call_tool:
this module itself will happily call whatever tool name it's given, same as the old connector would.
"""
import asyncio
import logging
import os
import threading
import time

from mcp import Client
from mcp.client.oauth import BearerAuth
from mcp.types import TextContent

from app import logs

log = logging.getLogger("mcp_client")

SCHEMA_TTL = 3600  # tool schemas change rarely; one hour between refreshes is plenty
CALL_TIMEOUT = 45  # a single tool call (Okghumo's own query time + network)


class MCPUnavailable(Exception):
    """Could not reach the Okghumo MCP server at all (no tool schemas, no cached ones either)."""


def _url() -> str:
    return os.environ["OKGHUMO_MCP_URL"]


async def _list_tools_async(token: str) -> list[dict]:
    async with Client(_url(), auth=BearerAuth(token)) as client:
        result = await client.list_tools()
    return [{"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
            for t in result.tools]


async def _call_tool_async(token: str, name: str, arguments: dict) -> str:
    async with Client(_url(), auth=BearerAuth(token)) as client:
        result = await client.call_tool(name, arguments, read_timeout_seconds=CALL_TIMEOUT)
    text = "\n".join(c.text for c in result.content if isinstance(c, TextContent))
    return f"error: {text or 'the tool reported an error'}" if result.is_error else text


_schema_cache: list[dict] | None = None
_schema_at = 0.0
_schema_lock = threading.Lock()


def list_tools(token: str) -> list[dict]:
    """All tools the Okghumo MCP server exposes (not yet filtered to the read-only allowlist). Cached
    process-wide (schemas don't depend on who's asking); falls back to a stale cache on a refresh error
    rather than failing a request over a schema that almost never changes.

    ponytail: opens and tears down one MCP session per cache refresh / per call_tool, not a pooled
    long-lived connection. Add session reuse if Okghumo MCP round-trips show up as real request latency.
    """
    global _schema_cache, _schema_at
    with _schema_lock:
        if _schema_cache is not None and time.time() - _schema_at < SCHEMA_TTL:
            return _schema_cache
        try:
            fresh = asyncio.run(_list_tools_async(token))
        except Exception as e:
            if _schema_cache is not None:
                logs.event(log, "schema_refresh_failed", logging.WARNING, error=type(e).__name__)
                return _schema_cache
            logs.event(log, "schema_fetch_failed", logging.ERROR, error=type(e).__name__)
            raise MCPUnavailable("could not list Okghumo MCP tools") from e
        _schema_cache, _schema_at = fresh, time.time()
        return fresh


def call_tool(token: str, name: str, arguments: dict) -> str:
    """Text result, or "error: ..." (never raises for a normal tool/business error, so the caller's
    existing `out.startswith("error:")` -> is_error convention keeps working unchanged)."""
    try:
        return asyncio.run(_call_tool_async(token, name, arguments or {}))
    except Exception as e:  # network/protocol failure, as opposed to a tool-reported error above
        logs.event(log, "call_failed", logging.WARNING, tool=name, error=type(e).__name__)
        return "error: could not reach Okghumo right now"
