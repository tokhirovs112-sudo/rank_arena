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


# ---- stored password hashes (admin password + one-time password live in D1)

PBKDF2_ITERATIONS = 20_000  # kept modest: Workers have a small CPU budget per request


def hash_password(password: str, salt: bytes | None = None, iterations: int = PBKDF2_ITERATIONS) -> str:
    import os

    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations)
    return f"pbkdf2${iterations}${salt.hex()}${digest.hex()}"


def verify_password(stored: str | None, given: str) -> bool:
    if not stored or not given:
        return False
    try:
        scheme, iterations, salt_hex, digest_hex = stored.split("$")
        if scheme != "pbkdf2":
            return False
        digest = hashlib.pbkdf2_hmac("sha256", given.encode(), bytes.fromhex(salt_hex), int(iterations))
    except ValueError:
        return False
    return hmac.compare_digest(digest.hex(), digest_hex)
