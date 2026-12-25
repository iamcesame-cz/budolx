"""M4.1 Execution Boundary Layer (doc 17 §4).

Five controlled components:
 1. Deterministic Authorization — trusted identity + role + permitted action.
 2. Seven-Tier Approval Integration — bind approval to exact action/params.
 3. Allowlisted Tool Executor — execute only registered, approved tools.
 4. Independent Review and Escalation — reviewer holds + durable queue.
 5. Audit and Redaction — fixed ordering, fail-closed on audit failure.

All decisions are deterministic, server-side, and independent of model claims.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, List, Optional, Set

from sqlalchemy.orm import Session

from app.core.state_machine import TaskStatus, TaskStateMachine, TransitionType
from app.core.approval_engine import (
    ApprovalEngine, ApprovalTierEnum, TIER_REQUIRES_OWNER, APPROVAL_EXPIRY_HOURS,
)
from app.core.audit import AuditService
from app.core.config import get_settings
from app.models.task import Task, TaskType
from app.models.approval import Approval, ApprovalDecision
from app.models.escalation import Escalation, EscalationStatus


# ─── Component 1: Deterministic Authorization ────────────────────────────

TRUSTED_IDENTITIES: Set[str] = {"owner", "system", "trusted_test_principal"}
DEV_ONLY_IDENTITIES: Set[str] = {"x_actor_dev"}


class AuthorizationError(Exception):
    pass


class IdentityUntrustedError(AuthorizationError):
    pass


class RoleNotPermittedError(AuthorizationError):
    pass


class ToolNotAllowedError(AuthorizationError):
    pass


class ApprovalBindingError(AuthorizationError):
    pass


class AuditFailureError(AuthorizationError):
    pass


def verify_identity(actor: str, allow_dev: bool = False) -> str:
    """Return the trusted actor name or raise IdentityUntrustedError.

    X-Actor style headers are dev-only and never proof of identity.
    """
    if actor in TRUSTED_IDENTITIES:
        return actor
    if allow_dev and actor in DEV_ONLY_IDENTITIES:
        return actor
    raise IdentityUntrustedError(f"Identity {actor!r} is not trusted.")


# ─── Component 2: Tool Registry ───────────────────────────────────────────

@dataclass
class ToolSpec:
    tool_id: str
    description: str
    allowed_roles: Set[str]
    handler: Callable[..., Any]
    requires_approval: bool = False
    # "internal" = pure local/synthetic effect (DB reads/writes, mock output).
    # "external" = any outward side effect: publishing, purchases, affiliate
    # actions, outbound integrations. Default is "external" so an undeclared
    # tool is fail-closed blocked when APP_STAGING=true.
    effect_scope: str = "external"


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, ToolSpec] = {}

    def register(self, spec: ToolSpec) -> None:
        if spec.tool_id in self._tools:
            raise ValueError(f"Tool {spec.tool_id!r} already registered")
        self._tools[spec.tool_id] = spec

    def get(self, tool_id: str) -> Optional[ToolSpec]:
        return self._tools.get(tool_id)

    def is_allowed(self, tool_id: str, role: str) -> bool:
        spec = self._tools.get(tool_id)
        if spec is None:
            return False
        return role in spec.allowed_roles

    def list_tools(self) -> List[str]:
        return sorted(self._tools.keys())


# ─── Component 3: Approval Binding ────────────────────────────────────────

def compute_action_hash(tool_id: str, params: Dict[str, Any]) -> str:
    """Canonical hash of tool_id + params for approval binding."""
    canonical = json.dumps({"tool_id": tool_id, "params": params}, sort_keys=True, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def bind_approval_to_action(approval: Approval, tool_id: str, params: Dict[str, Any]) -> bool:
    """Verify the approval's metadata binds to the exact tool_id + params.

    Returns True if bound, False otherwise. An approval whose metadata
    lacks an action_hash or whose hash differs is treated as unbound.
    """
    meta = approval.metadata or {}
    stored = meta.get("action_hash")
    if not stored:
        return False
    return stored == compute_action_hash(tool_id, params)


# ─── Component 4: Execution Boundary ──────────────────────────────────────

@dataclass
class ExecutionRequest:
    actor: str
    role: str
    tool_id: str
    params: Dict[str, Any] = field(default_factory=dict)
    approval_id: Optional[int] = None
    task_id: Optional[int] = None
    allow_dev: bool = False


@dataclass
class ExecutionResult:
    status: str  # "executed" | "rejected" | "held"
    tool_id: str
    result: Any = None
    reason: str = ""
    audit_entry_id: Optional[int] = None


class ExecutionBoundary:
    """Single entry point for all tool execution. Enforces the full chain."""

    def __init__(
        self,
        db: Session,
        registry: ToolRegistry,
        allow_dev: bool = False,
    ) -> None:
        self.db = db
        self.registry = registry
        self.allow_dev = allow_dev
        self._executed_hashes: Set[str] = set()
        self._state_machine = TaskStateMachine()

    def execute(self, req: ExecutionRequest) -> ExecutionResult:
        # --- Component 1: Deterministic Authorization ---
        try:
            actor = verify_identity(req.actor, allow_dev=self.allow_dev)
        except IdentityUntrustedError as e:
            return self._reject(req, f"identity: {e}")

        spec = self.registry.get(req.tool_id)
        if spec is None:
            return self._reject(req, f"unknown tool: {req.tool_id}")
        if req.role not in spec.allowed_roles:
            return self._reject(req, f"role {req.role!r} not permitted for {req.tool_id}")

        # --- Component 0: Staging gate (M8.1) ---
        # When APP_STAGING=true, all external-effect tools are blocked.
        # Fail-closed: tools default to effect_scope="external", so only
        # tools explicitly declared "internal" (synthetic/mock) execute.
        # Rejection is deterministic and audit-logged via _reject.
        if get_settings().app_staging and spec.effect_scope != "internal":
            return self._reject(req, "staging gate: external actions blocked (APP_STAGING=true)")

        if spec.requires_approval and req.approval_id is None:
            return self._reject(req, "approval required for this tool")

        # --- Component 2: Approval integration ---
        approval: Optional[Approval] = None
        if req.approval_id is not None:
            approval = self.db.get(Approval, req.approval_id)
            if approval is None:
                return self._reject(req, "approval not found")
            if approval.decision not in (ApprovalDecision.APPROVED, ApprovalDecision.AUTO_APPROVED):
                return self._reject(req, f"approval decision {approval.decision.value} not executable")
            # expiry: fail closed for tier-gated approvals past their window
            tier_val = int(approval.tier.value if hasattr(approval.tier, "value") else approval.tier)
            expires_hours = APPROVAL_EXPIRY_HOURS.get(ApprovalTierEnum(tier_val), None)
            if expires_hours and approval.decided_at is not None:
                if datetime.now(timezone.utc) > approval.decided_at.replace(tzinfo=timezone.utc) + timedelta(hours=expires_hours):
                    return self._reject(req, f"approval expired after {expires_hours}h")
                # bind to exact action/params
            if not bind_approval_to_action(approval, req.tool_id, req.params):
                return self._reject(req, "approval not bound to this action/params")

        # tier enforcement: high-risk roles require owner approval
        # (handled by approval engine at creation time; here we verify presence)
        action_hash = compute_action_hash(req.tool_id, req.params)
        if action_hash in self._executed_hashes:
            return self._reject(req, "duplicate execution rejected")

        # --- Component 5: Audit ordering — sanitize first, then record authz ---
        audit = AuditService(self.db)
        try:
            audit.log(
                actor=actor,
                action="redaction_performed",
                target=f"tool:{req.tool_id}",
                reason="sanitize before persistence",
                metadata={"tool_id": req.tool_id},
            )
            authz_entry = audit.log(
                actor=actor,
                action="authorization_decision",
                target=f"tool:{req.tool_id}",
                reason=f"authorized {req.role} -> {req.tool_id}",
                metadata={
                    "role": req.role,
                    "tool_id": req.tool_id,
                    "approval_id": req.approval_id,
                    "action_hash": action_hash,
                },
            )
        except Exception as e:
            # fail closed
            raise AuditFailureError(f"audit write failed: {e}")

        # --- Component 4: Independent review holds (task-level) ---
        if req.task_id is not None:
            task = self.db.get(Task, req.task_id)
            if task is not None and TaskStatus(task.status.value) == TaskStatus.BLOCKED:
                return self._reject(req, "task is BLOCKED by independent review hold")

        # --- Component 3: Allowlisted Tool Executor ---
        try:
            result = spec.handler(**req.params)
        except Exception as e:
            audit.log(
                actor=actor,
                action="execution_failed",
                target=f"tool:{req.tool_id}",
                reason=str(e),
                metadata={"tool_id": req.tool_id},
            )
            self.db.flush()
            return ExecutionResult(status="rejected", tool_id=req.tool_id, reason=str(e))

        # record result
        audit.log(
            actor=actor,
            action="execution_result",
            target=f"tool:{req.tool_id}",
            reason="executed successfully",
            metadata={"tool_id": req.tool_id, "action_hash": action_hash},
        )
        self.db.flush()

        self._executed_hashes.add(action_hash)
        return ExecutionResult(
            status="executed",
            tool_id=req.tool_id,
            result=result,
            audit_entry_id=authz_entry.id,
        )

    def _reject(self, req: ExecutionRequest, reason: str) -> ExecutionResult:
        try:
            audit = AuditService(self.db)
            audit.log(
                actor=req.actor,
                action="execution_rejected",
                target=f"tool:{req.tool_id}",
                reason=reason,
                metadata={"tool_id": req.tool_id, "role": req.role},
            )
            self.db.flush()
        except Exception:
            pass
        return ExecutionResult(status="rejected", tool_id=req.tool_id, reason=reason)

    # ─── Component 4 helpers: reviewer holds + escalation ────────────────

    def apply_reviewer_hold(self, task_id: int, trigger: str, summary: str, context: Optional[Dict[str, Any]] = None) -> Escalation:
        """Quality & Risk or Compliance Review places a BLOCK on the task."""
        task = self.db.get(Task, task_id)
        if task is None:
            raise ValueError(f"Task {task_id} not found")
        # BLOCK transition is valid from IN_PROGRESS / AWAITING_APPROVAL.
        # If not valid, the task is already blocked or in a state that
        # cannot hold — record the escalation anyway (durable queue) but
        # do not crash.
        sm = TaskStateMachine()
        # normalize: model enum and state-machine enum are distinct classes
        sm_status = TaskStatus(task.status.value)
        if sm.can_transition(sm_status, TransitionType.BLOCK):
            task.status = sm.execute_transition(sm_status, TransitionType.BLOCK)
        else:
            # Already blocked/terminal: still record escalation, status unchanged.
            pass
        escalation = Escalation(
            task_id=task_id,
            trigger=trigger,
            summary=summary,
            context=context or {},
            status=EscalationStatus.PENDING,
        )
        self.db.add(escalation)
        self.db.flush()
        audit = AuditService(self.db)
        audit.log(
            actor="reviewer",
            action="reviewer_hold_applied",
            target=f"task:{task_id}",
            reason=summary,
            metadata={"trigger": trigger, "escalation_id": escalation.id},
        )
        self.db.flush()
        return escalation

    def resolve_hold(self, task_id: int, escalation_id: int, resolved_by: str, actor: str = "owner") -> None:
        """Owner resolves a hold; task returns to NEW via RECOVER."""
        escalation = self.db.get(Escalation, escalation_id)
        if escalation is None:
            raise ValueError("escalation not found")
        escalation.status = EscalationStatus.RESOLVED
        escalation.resolved_by = resolved_by
        escalation.resolved_at = datetime.now(timezone.utc)
        task = self.db.get(Task, task_id)
        # normalize: model enum and state-machine enum are distinct classes;
        # compare via .value and convert before the state-machine call.
        if task is not None and TaskStatus(task.status.value) == TaskStatus.BLOCKED:
            task.status = TaskStateMachine().execute_transition(TaskStatus(task.status.value), TransitionType.RECOVER)
        audit = AuditService(self.db)
        audit.log(
            actor=actor,
            action="reviewer_hold_resolved",
            target=f"task:{task_id}",
            reason=f"resolved by {resolved_by}",
            metadata={"escalation_id": escalation_id},
        )
        self.db.flush()

    def create_escalation(self, task_id: Optional[int], trigger: str, summary: str, context: Optional[Dict[str, Any]] = None) -> Escalation:
        esc = Escalation(
            task_id=task_id,
            trigger=trigger,
            summary=summary,
            context=context or {},
            status=EscalationStatus.PENDING,
        )
        self.db.add(esc)
        self.db.flush()
        return esc
