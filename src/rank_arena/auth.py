"""Admin session: a signed cookie (HMAC-SHA256), no extra libraries."""

from __future__ import annotations

import hashlib
import hmac
import time

COOKIE_NAME = "ra_admin"
SESSION_SECONDS = 7 * 24 * 3600


def _sign(secret: str, payload: str) -> str:
    return hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()


def make_token(secret: str, now: float | None = None) -> str:
    expires = int((now or time.time()) + SESSION_SECONDS)
    payload = f"admin.{expires}"
    return f"{payload}.{_sign(secret, payload)}"


def verify_token(secret: str, token: str | None, now: float | None = None) -> bool:
    if not secret or not token:
        return False
    try:
        role, expires, signature = token.split(".")
    except ValueError:
        return False
    payload = f"{role}.{expires}"
    if role != "admin" or not hmac.compare_digest(signature, _sign(secret, payload)):
        return False
    try:
        return int(expires) > (now or time.time())
    except ValueError:
        return False


def check_password(expected: str, given: str) -> bool:
    if not expected:
        return False
    return hmac.compare_digest(expected.encode(), (given or "").encode())
