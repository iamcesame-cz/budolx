from __future__ import annotations
from dataclasses import dataclass
from enum import IntEnum
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.models.approval import Approval, ApprovalTier, ApprovalDecision
from app.models.task import Task, TaskStatus
from app.models.audit import AuditTrail


class ApprovalTierEnum(IntEnum):
    TIER_1 = 1  # Read-only
    TIER_2 = 2  # Low-risk internal
    TIER_3 = 3  # Reversible operational
    TIER_4 = 4  # External actions (publish, communicate)
    TIER_5 = 5  # Financial actions (spend, paid services)
    TIER_6 = 6  # High-risk (security, critical config)
    TIER_7 = 7  # Critical system changes (deploy, core engine)


TIER_REQUIRES_OWNER: Dict[ApprovalTierEnum, bool] = {
    ApprovalTierEnum.TIER_1: False,
    ApprovalTierEnum.TIER_2: False,
    ApprovalTierEnum.TIER_3: False,
    ApprovalTierEnum.TIER_4: True,
    ApprovalTierEnum.TIER_5: True,
    ApprovalTierEnum.TIER_6: True,
    ApprovalTierEnum.TIER_7: True,
}

TIER_DESCRIPTIONS: Dict[ApprovalTierEnum, str] = {
    ApprovalTierEnum.TIER_1: "Read-only operations",
    ApprovalTierEnum.TIER_2: "Low-risk internal operations",
    ApprovalTierEnum.TIER_3: "Reversible operational changes",
    ApprovalTierEnum.TIER_4: "External actions (publish, communicate)",
    ApprovalTierEnum.TIER_5: "Financial actions (spend, paid services)",
    ApprovalTierEnum.TIER_6: "High-risk (security, critical config)",
    ApprovalTierEnum.TIER_7: "Critical system changes (deploy, core engine)",
}

APPROVAL_EXPIRY_HOURS: Dict[ApprovalTierEnum, int] = {
    ApprovalTierEnum.TIER_4: 72,
    ApprovalTierEnum.TIER_5: 168,
    ApprovalTierEnum.TIER_6: 48,
    ApprovalTierEnum.TIER_7: 168,
}


class ApprovalEngineError(Exception):
    def __init__(self, message: str, tier: Optional[ApprovalTierEnum] = None):
        self.message = message
        self.tier = tier
        super().__init__(message)


@dataclass
class ApprovalResult:
    approved: bool
    approval_id: int
    decision: ApprovalDecision
    expires_at: Optional[datetime] = None


class ApprovalEngine:
    def __init__(self, db: Session):
        self.db = db

    def create_approval(
        self,
        task_id: int,
        tier: ApprovalTierEnum,
        action_summary: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ApprovalResult:
        task = self.db.get(Task, task_id)
        if not task:
            raise ApprovalEngineError(f"Task {task_id} not found", tier)

        requires_owner = TIER_REQUIRES_OWNER.get(tier, True)
        initial_decision = (
            ApprovalDecision.AUTO_APPROVED if not requires_owner else ApprovalDecision.PENDING
        )

        approval = Approval(
            task_id=task_id,
            tier=ApprovalTier(tier),
            action_summary=action_summary,
            decision=initial_decision,
            metadata=metadata or {},
        )
        self.db.add(approval)
        self.db.flush()

        expires_at = None
        if requires_owner:
            hours = APPROVAL_EXPIRY_HOURS.get(tier, 72)
            expires_at = datetime.utcnow() + timedelta(hours=hours)

        self._log_audit(
            actor="system",
            action="approval_created",
            target=f"approval:{approval.id}",
            reason=f"Tier {tier} approval for task {task_id}: {action_summary}",
            metadata={"tier": tier, "requires_owner": requires_owner},
        )

        return ApprovalResult(
            approved=not requires_owner,
            approval_id=approval.id,
            decision=initial_decision,
            expires_at=expires_at,
        )

    def decide_approval(
        self,
        approval_id: int,
        decision: ApprovalDecision,
        owner: str,
        reason: Optional[str] = None,
    ) -> ApprovalResult:
        approval = self.db.get(Approval, approval_id)
        if not approval:
            raise ApprovalEngineError(f"Approval {approval_id} not found")

        if approval.decision != ApprovalDecision.PENDING:
            raise ApprovalEngineError(f"Approval already decided: {approval.decision.value}")

        if decision not in (ApprovalDecision.APPROVED, ApprovalDecision.REJECTED):
            raise ApprovalEngineError("Decision must be APPROVED or REJECTED")

        approval.decision = decision
        approval.owner = owner
        approval.decision_reason = reason
        approval.decided_at = datetime.utcnow()
        self.db.flush()

        self._log_audit(
            actor=owner,
            action="approval_decided",
            target=f"approval:{approval_id}",
            reason=f"{decision.value}: {reason or 'no reason given'}",
            metadata={"tier": approval.tier.value, "task_id": approval.task_id},
        )

        return ApprovalResult(
            approved=decision == ApprovalDecision.APPROVED,
            approval_id=approval_id,
            decision=decision,
        )

    def check_expired_approvals(self) -> List[Approval]:
        now = datetime.utcnow()
        expired = self.db.query(Approval).filter(
            Approval.decision == ApprovalDecision.PENDING,
            Approval.decided_at.is_(None),
        ).all()

        result = []
        for approval in expired:
            hours = APPROVAL_EXPIRY_HOURS.get(ApprovalTierEnum(approval.tier.value), 72)
            created = approval.created_at
            if created and (now - created) > timedelta(hours=hours):
                approval.decision = ApprovalDecision.REJECTED
                approval.decision_reason = "Expired"
                approval.decided_at = now
                result.append(approval)

                self._log_audit(
                    actor="system",
                    action="approval_expired",
                    target=f"approval:{approval.id}",
                    reason=f"Tier {approval.tier.value} approval expired after {hours}h",
                    metadata={"tier": approval.tier.value},
                )

        return result

    def get_pending_for_task(self, task_id: int) -> List[Approval]:
        return self.db.query(Approval).filter(
            Approval.task_id == task_id,
            Approval.decision == ApprovalDecision.PENDING,
        ).all()

    def get_pending_for_owner(self, tier: Optional[ApprovalTierEnum] = None) -> List[Approval]:
        # Filter for pending approvals that require owner decision (tiers 4-7)
        owner_required_tiers = [t for t, req in TIER_REQUIRES_OWNER.items() if req]
        query = self.db.query(Approval).filter(
            Approval.decision == ApprovalDecision.PENDING,
            Approval.tier.in_([ApprovalTier(t) for t in owner_required_tiers]),
        )
        if tier:
            query = query.filter(Approval.tier == ApprovalTier(tier))
        return query.order_by(Approval.created_at).all()

    def _log_audit(
        self,
        actor: str,
        action: str,
        target: str,
        reason: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        audit = AuditTrail(
            actor=actor,
            action=action,
            target=target,
            reason=reason,
            metadata=metadata or {},
        )
        self.db.add(audit)


def get_approval_engine(db: Session) -> ApprovalEngine:
    return ApprovalEngine(db)