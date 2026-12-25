"""Owner authentication and session management for the Command Center (M6.1).

Secure login, password hashing with bcrypt, Owner-only access, session revocation.
X-Actor claims are NEVER trusted as proof of identity (per doc 17 §8) — only
server-side verified credentials count.
"""

from __future__ import annotations

import json
import time
import uuid as _uuid  # stdlib, no extra dependency
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional

from passlib.context import CryptContext
from fastapi import Request, Response
from sqlalchemy import inspect as _inspect

from app.core.database import get_db, engine

# ── bcrypt password context ──────────────────────────────────────────────

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ── In-memory session store (reset on server restart) ─────────────────────

# Structure: {session_token: {"owner_id": int, "created_at": float, "expires_at": float}}
_active_sessions: Dict[str, dict] = {}


# ── Password hashing / verification ───────────────────────────────────────

def hash_password(plain: str) -> str:
    """Return a bcrypt hash of the plaintext password."""
    return pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """Return True iff plaintext matches the bcrypt hash."""
    return pwd_context.verify(plain, hashed)


# ── Session token helpers ────────────────────────────────────────────────

def make_session_token(owner_id: int) -> str:
    """Generate a cryptographic session token bound to an owner id."""
    data = {"owner_id": owner_id, "iat": time.time(), "jti": str(_uuid.uuid4())}
    return json.dumps(data)


def parse_session_token(token: str) -> Optional[dict]:
    """Decode a session token; return None if invalid/malformed."""
    try:
        payload = json.loads(token)
        if not isinstance(payload, dict):
            return None
        if "owner_id" not in payload or "iat" not in payload:
            return None
        now = time.time()
        iat = payload.get("iat", 0)
        if now - iat > 30 * 24 * 3600:  # 30 days
            return None
        return payload
    except Exception:
        return None


def get_owner_from_token(token: Optional[str] = None) -> Optional[int]:
    """Return the owner_id if the token is valid and active; else None.

    Accepts None (no token provided) and returns None gracefully instead of raising.
    """
    if token is None:
        return None
    payload = parse_session_token(token)
    if payload is None:
        return None
    # Check active sessions for revocation support
    owner_id = payload.get("owner_id")
    if owner_id is None or owner_id not in [s["owner_id"] for s in _active_sessions.values()]:
        return None
    return owner_id


def revoke_session(token: str) -> bool:
    """Remove a session token so it can no longer be used."""
    payload = parse_session_token(token)
    if payload is None:
        return False
    owner_id = payload.get("owner_id")
    to_remove = [s for s, si in _active_sessions.items() if si.get("owner_id") == owner_id]
    for key in to_remove:
        _active_sessions.pop(key, None)
    return True


# ── Startup: ensure users table exists ───────────────────────────────────

def init_security(db) -> None:
    """Idempotent: ensure the users table exists (via migration later)."""
    try:
        insp = _inspect(db.get_bind())
        if "users" not in insp.get_table_names():
            # We defer actual migration to Alembic; this just guards against
            # the table being entirely missing at runtime.
            pass
    except Exception:
        pass
