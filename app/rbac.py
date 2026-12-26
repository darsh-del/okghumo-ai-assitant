"""Role -> allowed Okghumo MCP tools. READ-ONLY BY DESIGN (see CLAUDE.md).

Deny by default: a role only ever gets the tool NAMES listed here, and every name must be one of
READ_ONLY_TOOLS. `authenticate` is deliberately NOT listed: it sends an OTP to a phone, and the
service token comes from OKGHUMO_MCP_TOKEN instead.

Two tool-calling mechanisms both read this file (app/config.py's LLM_PROVIDER picks which one runs):
  * anthropic (default): Anthropic's own server-side MCP connector. `mcp_toolset(role)` builds the
    connector's allowlist dict, sent as one of the request's `tools` alongside `mcp_servers`.
  * bedrock: app/mcp_client.py's client-side MCP calling (Bedrock has no MCP connector). `tool_names_for_role`
    is enough there; app/assistant.py turns the names into real tool schemas and enforces the allowlist
    again before any call_tool.
"""

READ_ONLY_TOOLS = frozenset({
    "get_analysis_capabilities", "get_analysis_summary", "get_booking_source_breakdown",
    "get_booking_trends", "get_agent_outstandings", "get_agent_ledger",
    "get_collection_summary", "get_bookings", "get_booking_details",
})

_ANALYTICS = ["get_analysis_capabilities", "get_analysis_summary", "get_booking_source_breakdown",
              "get_booking_trends", "get_collection_summary"]

ROLE_TOOLS: dict[str, list[str]] = {
    "admin": sorted(READ_ONLY_TOOLS),
    "staff": _ANALYTICS + ["get_bookings", "get_booking_details"],  # no agent balances
    "viewer": _ANALYTICS,
    # OkGhumo vendor roles (WhatsApp bot): own-client data only, enforced by the token's clientId
    "vendor": sorted(READ_ONLY_TOOLS),
    "superVendor": sorted(READ_ONLY_TOOLS),
}

# Fail at import, not at request time, if anyone adds a non-allowlisted (potentially write) tool.
for _role, _tools in ROLE_TOOLS.items():
    assert set(_tools) <= READ_ONLY_TOOLS, f"{_role} has non-read-only tools: {set(_tools) - READ_ONLY_TOOLS}"


def tool_names_for_role(role: str | None) -> list[str]:
    """The Okghumo tool names this role may use. Raises KeyError for unknown roles (deny by default)."""
    return ROLE_TOOLS[role]


def mcp_toolset(role: str | None) -> dict:
    """Anthropic MCP-connector allowlist for this role (the `anthropic` LLM_PROVIDER path only).
    Raises KeyError for unknown roles (deny by default)."""
    allowed = tool_names_for_role(role)
    return {
        "type": "mcp_toolset",
        "mcp_server_name": "okghumo",
        "default_config": {"enabled": False},  # tools the server adds later stay off
        "configs": {t: {"enabled": True} for t in allowed},
    }
