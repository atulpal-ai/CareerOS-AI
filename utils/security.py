"""Security helpers: CSRF validation, validation and audit logging."""
from __future__ import annotations
import hmac, json, re, secrets
from functools import wraps
from flask import abort, request, session
from database.db import execute

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def csrf_protect(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            expected = session.get("csrf_token")
            supplied = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
            if not expected or not supplied or not hmac.compare_digest(expected, supplied):
                abort(400, description="Invalid or missing CSRF token.")
        return view(*args, **kwargs)
    return wrapped


def audit(user_id, event, metadata=None):
    try:
        execute("INSERT INTO audit_logs(user_id,event,metadata_json) VALUES(?,?,?)", (user_id, event, json.dumps(metadata or {}, default=str)))
    except Exception:
        pass


def valid_email(email):
    return bool(EMAIL_RE.match(email or ""))


def new_csrf():
    token = secrets.token_urlsafe(32)
    session["csrf_token"] = token
    return token


# Simple in-memory login throttle (per IP + identifier). Use Redis or Flask-Limiter when running multiple workers.
import time
_FAILS: dict = {}

def rate_limited(key, limit=5, window=600):
    now = time.time(); hits = [t for t in _FAILS.get(key, []) if now - t < window]
    _FAILS[key] = hits
    return len(hits) >= limit

def record_failure(key):
    _FAILS.setdefault(key, []).append(time.time())

def clear_failures(key):
    _FAILS.pop(key, None)
