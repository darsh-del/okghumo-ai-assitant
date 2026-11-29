"""Dashboard RBAC (people who log into the console). Separate from app/rbac.py, which limits the MODEL's MCP tools.

Two roles. admin = everything. user = deliberately minimal for now; widen it HERE only.
Every /api route declares the one permission it needs (users.require); the UI hides links using the same list from /api/me.
"""
PERMS = {
    "home.view", "agents.view", "agents.manage", "inbox.view", "results.view",
    "knowledge.view", "activity.view", "campaigns.view", "templates.view", "users.manage", "settings.view", "offers.view", "offers.manage",
}
ROLE_PERMS: dict[str, frozenset] = {
    "admin": frozenset(PERMS),
    "user": frozenset({"home.view", "agents.view", "inbox.view", "results.view"}),
}
assert all(p <= PERMS for p in ROLE_PERMS.values())


def perms_for(role: str) -> list[str]:
    return sorted(ROLE_PERMS.get(role, ()))  # unknown role -> nothing (deny by default)
