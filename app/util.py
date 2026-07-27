from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import uuid
from datetime import datetime, timezone

GST_RATE = 0.18
PHONE_RE = re.compile(r"^\+?[0-9]{8,15}$")

LICENSE_DAYS = {"trial": 15, "student": 90, "corporate": 365, "enterprise": 365}


def utcnow() -> datetime:
    """UTC now as naive datetime for SQLite-friendly comparisons."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def as_naive_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def new_id() -> str:
    return uuid.uuid4().hex


def strong_password(pw: str) -> bool:
    return bool(
        len(pw) >= 8
        and re.search(r"[A-Z]", pw)
        and re.search(r"[a-z]", pw)
        and re.search(r"[0-9]", pw)
        and re.search(r"[^A-Za-z0-9]", pw)
    )


def gst_breakdown(base: float) -> dict:
    gst = round(base * GST_RATE, 2)
    total = round(base + gst, 2)
    return {"base": round(base, 2), "gst_rate": GST_RATE, "gst": gst, "total": total}


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sign(payload: str, secret: str) -> str:
    return hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()


def verify_sign(payload: str, secret: str, sig: str) -> bool:
    return hmac.compare_digest(sign(payload, secret), sig)


def license_key() -> str:
    return "EAKC-" + "-".join(secrets.token_hex(2).upper() for _ in range(4))


def activation_code() -> str:
    return secrets.token_urlsafe(16)


def otp6() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"
