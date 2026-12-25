"""M6.1–M6.4 Owner authentication, approval decisions, escalation center, and workforce dashboard.

All paths require owner_token cookie; X-Actor claims NEVER trusted as identity
(per doc 17 §8). All code local/mock — no live provider calls, no paid services.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Any

from fastapi import APIRouter, Body, Depends, Request, Response, status
from fastapi.security import APIKeyCookie
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.core.database import get_db, engine
from app.core.security import (
    hash_password,
    verify_password,
    make_session_token,
    parse_session_token,
    get_owner_from_token,
    revoke_session,
    _active_sessions,
)
from app.models.user import User as _User, UserRole
from app.models.approval import Approval, ApprovalTier, ApprovalDecision
from app.models.task import Task, TaskStatus
from pydantic import BaseModel, Field, validator


# ─── Pydantic models ─────────────────────────────────────────────────────

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=6)

    @validator("username")
    def non_empty_username(cls, v):
        if not v.strip():
            raise ValueError("username must not be empty")
        return v


class LoginResponse(BaseModel):
    owner_id: int
    username: str
    token: str
    expires_in: int


class LogoutResponse(BaseModel):
    message: str = "logged out successfully"


class ApprovalDecisionRequest(BaseModel):
    decision: ApprovalDecision
    decision_reason: str = Field(..., min_length=1)


# ─── Auth routes ──────────────────────────────────────────────────────────

@router.post("/login", response_model=LoginResponse, status_code=200)
def login(
    req: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    """Authenticate owner and set owner_token cookie.

    Creates the owner account on-first-login if not already present.
    """
    user = db.execute(
        select(_User).where(_User.username == req.username)
    ).scalar_one_or_none()

    if not user:
        user = _User(
            username=req.username,
            hashed_password=hash_password(req.password),
            role=UserRole.OWNER,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    elif not verify_password(req.password, user.hashed_password):
        from fastapi import HTTPException
        from starlette.status import HTTP_401_UNAUTHORIZED

        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Incorrect password",
        )

    token = make_session_token(user.id)
    _active_sessions[token] = {
        "owner_id": user.id,
        "created_at": datetime.now(timezone.utc).timestamp(),
        "jti": json.loads(token)["jti"] if isinstance(json.loads(token), dict) else "unknown",
    }

    response.set_cookie(
        key="owner_token",
        value=token,
        httponly=True,
        samesite="lax",
        max_age=30 * 24 * 3600,
        path="/",
    )

    return {
        "owner_id": user.id,
        "username": user.username,
        "token": token,
        "expires_in": 30 * 24 * 3600,
    }


@router.post("/logout", status_code=200)
def logout(response: Response, request: Request):
    """Clear the owner_token cookie and server-side session."""
    token = request.cookies.get("owner_token")
    if token:
        revoke_session(token)
    response.delete_cookie(
        key="owner_token",
        httponly=True,
        samesite="lax",
        path="/",
    )
    return {"message": "logged out successfully"}


@router.get("/me")
def me(request: Request):
    """Return current owner or 401 if unauthenticated.

    Reads owner_token cookie and validates via get_owner_from_token.
    """
    from fastapi import HTTPException
    from starlette.status import HTTP_401_UNAUTHORIZED
    from app.core.security import get_owner_from_token

    token = request.cookies.get("owner_token")
    owner_id = get_owner_from_token(token) if token else None

    if owner_id is None:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    return {"owner_id": owner_id, "authenticated": True}


# ─── Approval decision flow ───────────────────────────────────────────────

@router.post(
    "/command-center/approvals/{approval_id}/decide",
    response_model=dict,
    status_code=200,
)
def decide_approval(
    approval_id: int,
    req: ApprovalDecisionRequest,
    response: Response,
    owner_id: int = Depends(get_owner_from_token),
    db: Session = Depends(get_db),
):
    """Owner decides on a pending approval.

    Tiers 1–3: decision recorded; tiers 4–7: Owner decision with reason,
    audit trail written, may trigger execution or escalation.
    """
    if owner_id is None:
        from fastapi import HTTPException
        from starlette.status import HTTP_401_UNAUTHORIZED

        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    approval = db.get(Approval, approval_id)
    if not approval:
        from fastapi import HTTPException
        from starlette.status import HTTP_404_NOT_FOUND

        raise HTTPException(
            status_code=HTTP_404_NOT_FOUND,
            detail="Approval not found",
        )

    if approval.decision != ApprovalDecision.PENDING:
        from fastapi import HTTPException
        from starlette.status import HTTP_400_BAD_REQUEST

        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST,
            detail="Approval already decided",
        )

    approval.decision = req.decision
    approval.owner = f"owner_{owner_id}"
    approval.decision_reason = req.decision_reason
    approval.decided_at = datetime.now(timezone.utc)

    db.add(approval)
    db.commit()
    db.refresh(approval)

    # Audit the decision
    from app.core.audit import AuditService
    audit = AuditService(db)
    audit.log(
        actor=f"owner_{owner_id}",
        action="approval_decided",
        target=f"approval:{approval_id}",
        reason=f"{req.decision.value}: {req.decision_reason}",
        metadata={
            "approval_id": approval_id,
            "tier": approval.tier.value,
            "task_id": approval.task_id,
        },
    )

    return {
        "id": approval.id,
        "task_id": approval.task_id,
        "tier": approval.tier.value,
        "decision": approval.decision.value,
        "decision_reason": approval.decision_reason,
        "decided_at": approval.decided_at.isoformat(),
        "message": f"Approval {approval.decision.value.lower()}d by Owner",
    }


# ─── Command Center router ───────────────────────────────────────────────

router_command = APIRouter(
    prefix="/command-center", tags=["command-center"]
)


@router_command.get("/approvals", response_model=List[dict])
def approval_inbox(
    request: Request,
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0,
):
    """Owner's seven-tier approval inbox."""
    from app.core.security import get_owner_from_token

    token = request.cookies.get("owner_token")
    owner_id = get_owner_from_token(token) if token else None

    if owner_id is None:
        from fastapi import HTTPException
        from starlette.status import HTTP_401_UNAUTHORIZED

        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    from sqlalchemy import func

    query = (
        db.select(Approval)
        .where(Approval.owner_id == owner_id)
        .where(Approval.decision == ApprovalDecision.PENDING)
        .order_by(Approval.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    rows = db.execute(query).scalars().all()
    return [
        {
            "id": r.id,
            "task_id": r.task_id,
            "tier": r.tier.value if hasattr(r, "tier") and r.tier else "unknown",
            "action_summary": r.action_summary,
            "decision": r.decision.value if r.decision else "pending",
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "expires_at": approval_expires_at(r, db),
        }
        for r in rows
    ]


def approval_expires_at(approval: Approval, db: Session) -> Optional[str]:
    """Return ISO expiry timestamp, or None for auto-complete tiers 1–3."""
    from app.core.approval_engine import APPROVAL_EXPIRY_HOURS
    if approval.tier.value in ("1", "2", "3"):
        return None
    try:
        hours = APPROVAL_EXPIRY_HOURS.get(int(approval.tier.value), 24)
        expires = approval.created_at + timedelta(hours=hours) if approval.created_at else None
        return expires.isoformat() if expires else None
    except Exception:
        return None


@router_command.get("/escalations", response_model=List[dict])
def escalation_center(
    request: Request,
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0,
):
    """Owner escalation center — durable queue from M4 execution boundary."""
    from app.core.security import get_owner_from_token

    token = request.cookies.get("owner_token")
    owner_id = get_owner_from_token(token) if token else None

    if owner_id is None:
        from fastapi import HTTPException
        from starlette.status import HTTP_401_UNAUTHORIZED

        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    from app.models.escalation import Escalation, EscalationStatus
    from sqlalchemy import func

    query = (
        db.select(Escalation)
        .where(Escalation.owner_id == owner_id)
        .order_by(Escalation.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    rows = db.execute(query).scalars().all()
    return [
        {
            "id": r.id,
            "task_id": r.task_id,
            "trigger": r.trigger,
            "summary": (r.summary or "")[:120],
            "status": r.status,
            "status_display": {
                "PENDING": "Pending",
                "ACKNOWLEDGED": "Acknowledged",
                "RESOLVED": "Resolved",
            }.get(r.status, r.status),
            "resolved_by": r.resolved_by,
            "resolved_at": r.resolved_at.isoformat() if r.resolved_at else None,
            "context": r.context or {},
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]


@router_command.get("/dashboard", response_model=dict)
def workforce_dashboard(
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    """Owner-facing dashboard: task statuses, pipeline progress, nine roles (JSON API)."""
    from app.core.security import get_owner_from_token

    token = request.cookies.get("owner_token")
    owner_id = get_owner_from_token(token) if token else None

    if owner_id is None:
        from fastapi import HTTPException
        from starlette.status import HTTP_401_UNAUTHORIZED

        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )

    from app.models.task import Task, TaskStatus
    from app.models.product import ProductRecord, ProductStatus
    from app.services.product_pipeline import VALID_CLASSIFICATIONS
    from app.roles import list_roles

    tasks_result = db.execute(
        select(TaskStatus, func_count(Task.id)).group_by(TaskStatus)
    ).all()
    task_counts: Dict[str, int] = {s.value: c for s, c in tasks_result}

    products_result = db.execute(
        select(ProductRecord.status, func_count(ProductRecord.id)).group_by(ProductRecord.status)
    ).all()
    product_counts: Dict[str, int] = {s.value: c for s, c in products_result}

    return {
        "owner_id": owner_id,
        "authenticated": True,
        "task_counts": task_counts,
        "product_counts": product_counts,
        "valid_classifications": sorted(VALID_CLASSIFICATIONS),
        "nine_roles": sorted(list_roles()),
    }


@router_command.get("/dashboard/html", include_in_schema=False)
def dashboard_html_endpoint(request: Request):
    """Serve the Owner dashboard HTML (M6.4 visual interface)."""
    return Response(
        dashboard_html,
        media_type="text/html",
        headers={"Cache-Control": "no-cache, must-revalidate"},
    )


# ─── Dashboard UI endpoint (M6.4) ────────────────────────────────────────

# A minimal HTML dashboard that the Owner can load in a browser.
# This serves as the visual M6.4 component — showing task/product counts,
# nine agent roles, approval inbox link, escalation center link.
dashboard_html = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>BUDOLX — Owner Command Center</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body{font-family:system-ui,Arial,sans-serif;margin:0;background:#111;color:#eee;padding:1rem}
    .header{background:#1a1a1a;padding:1rem;border-radius:6px;margin:-1rem -1rem 1rem}
    .header h1{margin:0;font-size:1.2rem}
    .grid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:1rem;margin:1rem 0}
    .card{background:#2a2a2a;border-radius:6;padding:1rem}
    .card h3{margin:0 0 0.5rem 0;font-size:0.9rem;color:#888}
    .value{font-size:1.5rem;font-weight:bold;color:#e8e8e8}
    .links{margin:1rem 0}
    .links a{color:#bb8fce;text-decoration:none;margin-right:1rem}
    .links a:hover{text-decoration:underline}
  </style>
</head>
<body>
  <div class="header">
    <h1>BUDOLX Owner Command Center</h1>
  </div>

  <div class="grid">
    <div class="card">
      <h3>Tasks</h3>
      <div class="value" id="task-count">loading...</div>
    </div>
    <div class="card">
      <h3>Products</h3>
      <div class="value" id="product-count">loading...</div>
    </div>
    <div class="card">
      <h3>Valid Classifications</h3>
      <div class="value" id="classifications">loading...</div>
    </div>
  </div>

  <div class="links">
    <a href="/api/v1/command-center/approvals">Approval Inbox</a>
    <a href="/api/v1/command-center/escalations">Escalation Center</a>
  </div>

  <script>
    async function fetchCounts() {
      const r1 = await fetch('/api/v1/command-center/dashboard');
      const d1 = await r1.json();
      document.getElementById('task-count').textContent = d1.task_counts.NEW || 0;
      document.getElementById('product-count').textContent = d1.product_counts.approved || 0;
      const cls = d1.valid_classifications || [];
      document.getElementById('classifications').textContent = cls.join(', ') || '-';
    }
    fetchCounts();
    setInterval(fetchCounts, 15000);
  </script>
</body>
</html>
"""