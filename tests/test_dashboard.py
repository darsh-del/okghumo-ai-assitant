import os

import jwt
import pytest
from fastapi.testclient import TestClient

from app import users
from app.db import run
from app.main import app

os.environ.update(SUPERADMIN_EMAIL="boss@example.com", SUPERADMIN_USERNAME="boss", SUPERADMIN_PASSWORD="correct-horse-1", COOKIE_SECURE="0")


@pytest.fixture(autouse=True)
def seed():
    run("DELETE FROM users")
    users._fails.clear()
    users.ensure_superadmin()


def client():
    return TestClient(app, base_url="http://localhost")


def login(who="boss", pw="correct-horse-1"):
    c = client()
    return c, c.post("/api/auth/login", json={"login": who, "password": pw})


def make_user(admin, role="user", name="bob"):
    return admin.post("/api/users", json={"email": f"{name}@example.com", "username": name, "password": "long-enough-pw", "role": role})


def test_login_by_email_or_username_and_wrong_password():
    assert login("boss")[1].status_code == 200
    assert login("BOSS@example.com")[1].json()["is_super"] is True
    assert login("boss", "nope")[1].status_code == 401
    assert login("ghost", "x")[1].status_code == 401


def test_lockout_after_5_failures():
    for _ in range(5):
        login("boss", "bad")
    assert login("boss")[1].status_code == 429


def test_no_cookie_no_access():
    assert client().get("/api/me").status_code == 401
    assert client().get("/api/agents").status_code == 401


def test_user_is_limited_admin_is_not():
    admin, _ = login()
    assert make_user(admin).status_code == 201
    u, r = login("bob", "long-enough-pw")
    assert r.json()["role"] == "user" and "users.manage" not in r.json()["perms"]
    for ok in ("/api/agents", "/api/stats", "/api/conversations", "/api/results"):
        assert u.get(ok).status_code == 200, ok
    for no in ("/api/knowledge", "/api/activity", "/api/campaigns", "/api/templates", "/api/users"):
        assert u.get(no).status_code == 403, no
    assert u.post("/api/users", json={}).status_code == 403
    for yes in ("/api/knowledge", "/api/activity", "/api/campaigns", "/api/templates", "/api/users"):
        assert admin.get(yes).status_code == 200, yes


def test_no_dummy_data_and_aanya_gone():
    admin, _ = login()
    assert [a["id"] for a in admin.get("/api/agents").json()] == ["okghumo", "voice"]
    assert admin.get("/api/conversations").json() == [] and admin.get("/api/stats").json()["conversations"] == 0
    for p in ("knowledge", "activity", "campaigns", "templates", "offers"):
        assert admin.get(f"/api/{p}").json() == [], p


def test_offers_admin_manages_user_cannot():
    admin, _ = login()
    make_user(admin)
    u, _ = login("bob", "long-enough-pw")
    assert u.get("/api/offers").status_code == 403 and u.post("/api/offers", json={"title": "x"}).status_code == 403
    o = admin.post("/api/offers", json={"title": "Monsoon 10%", "code": "RAIN10"}).json()
    assert admin.get("/api/offers").json()[0]["title"] == "Monsoon 10%"
    assert admin.patch(f"/api/offers/{o['id']}", json={"active": False}).json()["active"] is False
    assert admin.delete(f"/api/offers/{o['id']}").status_code == 204 and admin.get("/api/offers").json() == []


def test_role_change_applies_immediately():
    admin, _ = login()
    uid = make_user(admin).json()["id"]
    u, _ = login("bob", "long-enough-pw")
    assert u.get("/api/knowledge").status_code == 403
    admin.patch(f"/api/users/{uid}", json={"role": "admin"})
    assert u.get("/api/knowledge").status_code == 200
    admin.patch(f"/api/users/{uid}", json={"active": False})
    assert u.get("/api/me").status_code == 401


def test_super_admin_is_protected():
    admin, r = login()
    sid = r.json()["id"]
    assert admin.patch(f"/api/users/{sid}", json={"role": "user"}).status_code == 403
    assert admin.patch(f"/api/users/{sid}", json={"active": False}).status_code == 403


def test_dashboard_token_is_not_a_vendor_token_and_vice_versa():
    admin, _ = login()
    tok = admin.cookies["session"]
    assert TestClient(app).post("/chat", json={"messages": [{"role": "user", "content": "hi"}]},
                                headers={"Authorization": f"Bearer {tok}"}).status_code == 401  # aud=dashboard rejected by /chat
    vendor = jwt.encode({"sub": "1", "role": "admin"}, "s", algorithm="HS256")
    c = client()
    c.cookies.set("session", vendor)
    assert c.get("/api/me").status_code == 401  # vendor token (no aud) can't open the dashboard


def test_password_not_stored_plain():
    assert "correct-horse-1" not in run("SELECT pw_hash FROM users")[0]["pw_hash"]
