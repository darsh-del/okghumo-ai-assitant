"""Dashboard login + RBAC. Own users table; passwords are scrypt-hashed; session = httpOnly SameSite=Strict cookie
holding a JWT with aud="dashboard" (so it is rejected by the vendor chat endpoints, which verify no audience).

Super admin is created at startup from SUPERADMIN_EMAIL / SUPERADMIN_USERNAME / SUPERADMIN_PASSWORD (env, never in git).
The super admin can't be demoted, disabled or deleted through the API.

ponytail: login lockout is in-memory (one process); move to the DB/Redis with more than one API process.
"""
import hashlib
import hmac
import logging
import os
import re
import secrets
import time
from datetime import datetime, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field

from app import logs, ratelimit
from app.db import run
from app.perms import perms_for

log = logging.getLogger("users")
router = APIRouter(prefix="/api")
COOKIE, TTL = "session", 8 * 3600
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def hash_pw(pw: str) -> str:
    salt = secrets.token_bytes(16)
    return f"scrypt${salt.hex()}${hashlib.scrypt(pw.encode(), salt=salt, n=2**14, r=8, p=1).hex()}"


def check_pw(pw: str, stored: str) -> bool:
    try:
        _, salt, h = stored.split("$")
        got = hashlib.scrypt(pw.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1)
        return hmac.compare_digest(got, bytes.fromhex(h))
    except ValueError:
        return False


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def ensure_superadmin() -> None:
    """Idempotent. Creates the super admin once; never overwrites an existing password."""
    email, user, pw = (os.environ.get(k, "").strip() for k in ("SUPERADMIN_EMAIL", "SUPERADMIN_USERNAME", "SUPERADMIN_PASSWORD"))
    if run("SELECT 1 FROM users WHERE is_super=1"):
        return
    if not (email and user and pw):
        logs.event(log, "superadmin_not_configured", logging.WARNING)
        return
    run("INSERT INTO users(email,username,name,pw_hash,role,is_super,created_at) VALUES(?,?,?,?,?,1,?)",
        (email.lower(), user.lower(), "Super Admin", hash_pw(pw), "admin", _now()))
    logs.event(log, "superadmin_created")


def public(r) -> dict:
    return {"id": r["id"], "email": r["email"], "username": r["username"], "name": r["name"], "role": r["role"],
            "is_super": bool(r["is_super"]), "active": bool(r["active"]), "perms": perms_for(r["role"])}


def _token(uid: int) -> str:
    return jwt.encode({"sub": str(uid), "aud": "dashboard", "exp": int(time.time()) + TTL}, os.environ["JWT_SECRET"], algorithm="HS256")


def current(request: Request) -> dict:
    """The logged-in user, re-read from the DB on EVERY request, so role changes / disabling apply immediately."""
    tok = request.cookies.get(COOKIE)
    try:
        uid = int(jwt.decode(tok or "", os.environ["JWT_SECRET"], algorithms=["HS256"], audience="dashboard")["sub"])
    except (jwt.PyJWTError, ValueError, KeyError):
        raise HTTPException(401, "not signed in")
    rows = run("SELECT * FROM users WHERE id=? AND active=1", (uid,))
    if not rows:
        raise HTTPException(401, "not signed in")
    return public(rows[0])


def require(perm: str):
    def dep(u: dict = Depends(current)) -> dict:
        if perm not in u["perms"]:
            raise HTTPException(403, "not allowed")
        return u
    return dep


_fails: dict[str, list[float]] = {}


class LoginIn(BaseModel):
    login: str = Field(min_length=1, max_length=200)  # email OR username
    password: str = Field(min_length=1, max_length=200)


@router.post("/auth/login")
def login(body: LoginIn, request: Request, resp: Response):
    key = body.login.strip().lower()
    recent = [t for t in _fails.get(key, []) if t > time.time() - 900]
    if len(recent) >= 5:
        raise HTTPException(429, "too many attempts, try again in 15 minutes", headers={"Retry-After": "900"})
    ratelimit.enforce("login", request.client.host if request.client else "?", [("min", 20, 60)])
    rows = run("SELECT * FROM users WHERE (email=? OR username=?) AND active=1", (key, key))
    ok = check_pw(body.password, rows[0]["pw_hash"] if rows else "scrypt$00$00")  # same work whether or not the user exists
    if not (rows and ok):
        _fails[key] = recent + [time.time()]
        logs.event(log, "login_failed", logging.WARNING)
        raise HTTPException(401, "wrong email/username or password")
    _fails.pop(key, None)
    resp.set_cookie(COOKIE, _token(rows[0]["id"]), max_age=TTL, httponly=True, samesite="strict",
                    secure=os.environ.get("COOKIE_SECURE", "1") != "0", path="/")
    logs.event(log, "login_ok", user=rows[0]["id"])
    return public(rows[0])


@router.post("/auth/logout", status_code=204)
def logout(resp: Response):
    resp.delete_cookie(COOKIE, path="/")


@router.get("/me")
def me(u: dict = Depends(current)):
    return u


# ---- user management (admin only) ----
class UserIn(BaseModel):
    email: str = Field(max_length=200)
    username: str = Field(min_length=3, max_length=40, pattern=r"^[A-Za-z0-9_.-]+$")
    name: str = Field(default="", max_length=80)
    password: str = Field(min_length=10, max_length=200)
    role: str = Field(default="user", pattern="^(admin|user)$")


class UserPatch(BaseModel):
    role: str | None = Field(default=None, pattern="^(admin|user)$")
    active: bool | None = None
    password: str | None = Field(default=None, min_length=10, max_length=200)


@router.get("/users")
def list_users(_: dict = Depends(require("users.manage"))):
    return [public(r) for r in run("SELECT * FROM users ORDER BY id")]


@router.post("/users", status_code=201)
def create_user(body: UserIn, _: dict = Depends(require("users.manage"))):
    if not EMAIL.match(body.email):
        raise HTTPException(422, "invalid email")
    if run("SELECT 1 FROM users WHERE email=? OR username=?", (body.email.lower(), body.username.lower())):
        raise HTTPException(409, "email or username already exists")
    run("INSERT INTO users(email,username,name,pw_hash,role,created_at) VALUES(?,?,?,?,?,?)",
        (body.email.lower(), body.username.lower(), body.name, hash_pw(body.password), body.role, _now()))
    return public(run("SELECT * FROM users WHERE email=?", (body.email.lower(),))[0])


@router.patch("/users/{uid}")
def patch_user(uid: int, body: UserPatch, me: dict = Depends(require("users.manage"))):
    rows = run("SELECT * FROM users WHERE id=?", (uid,))
    if not rows:
        raise HTTPException(404, "no such user")
    if rows[0]["is_super"] and (body.role == "user" or body.active is False):
        raise HTTPException(403, "the super admin can't be demoted or disabled")
    if uid == me["id"] and body.active is False:
        raise HTTPException(403, "you can't disable yourself")
    if body.role:
        run("UPDATE users SET role=? WHERE id=?", (body.role, uid))
    if body.active is not None:
        run("UPDATE users SET active=? WHERE id=?", (int(body.active), uid))
    if body.password:
        run("UPDATE users SET pw_hash=? WHERE id=?", (hash_pw(body.password), uid))
    return public(run("SELECT * FROM users WHERE id=?", (uid,))[0])
