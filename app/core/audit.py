from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import select, desc

from app.models.audit import AuditTrail, RedactionEvent
from app.models.task import Task
from app.models.approval import Approval


@dataclass
class AuditEntry:
    id: int
    actor: str
    action: str
    target: Optional[str]
    reason: Optional[str]
    timestamp: datetime
    metadata: Dict[str, Any]


class AuditService:
    def __init__(self, db: Session):
        self.db = db

    def log(
        self,
        actor: str,
        action: str,
        target: Optional[str] = None,
        reason: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AuditTrail:
        audit = AuditTrail(
            actor=actor,
            action=action,
            target=target,
            reason=reason,
            metadata=metadata or {},
        )
        self.db.add(audit)
        self.db.flush()
        return audit

    def log_task_created(self, actor: str, task_id: int, task_type: str) -> AuditTrail:
        return self.log(
            actor=actor,
            action="task_created",
            target=f"task:{task_id}",
            reason=f"Created {task_type} task",
            metadata={"task_type": task_type},
        )

    def log_task_status_changed(
        self, actor: str, task_id: int, old_status: str, new_status: str
    ) -> AuditTrail:
        # Ensure JSON-serializable values
        def _to_str(v):
            return v.value if hasattr(v, "value") else v
        return self.log(
            actor=actor,
            action="task_status_changed",
            target=f"task:{task_id}",
            reason=f"Status: {old_status} -> {new_status}",
            metadata={"old_status": _to_str(old_status), "new_status": _to_str(new_status)},
        )

    def log_approval_created(
        self, actor: str, approval_id: int, tier: int, task_id: int
    ) -> AuditTrail:
        return self.log(
            actor=actor,
            action="approval_created",
            target=f"approval:{approval_id}",
            reason=f"Tier {tier} approval requested for task {task_id}",
            metadata={"tier": tier, "task_id": task_id},
        )

    def log_approval_decided(
        self, actor: str, approval_id: int, decision: str, tier: int, reason: Optional[str] = None
    ) -> AuditTrail:
        return self.log(
            actor=actor,
            action="approval_decided",
            target=f"approval:{approval_id}",
            reason=f"{decision}: {reason or 'no reason given'}",
            metadata={"tier": tier, "decision": decision},
        )

    def log_agent_action(
        self, actor: str, agent_role: str, task_id: int, action_type: str, metadata: Optional[Dict[str, Any]] = None
    ) -> AuditTrail:
        return self.log(
            actor=actor,
            action=f"agent_{action_type}",
            target=f"task:{task_id}",
            reason=f"{agent_role} performed {action_type}",
            metadata={**(metadata or {}), "agent_role": agent_role, "task_id": task_id},
        )

    def log_redaction(
        self,
        actor: str,
        data_type: str,
        action_taken: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> RedactionEvent:
        redaction = RedactionEvent(
            data_type=data_type,
            action_taken=action_taken,
            metadata=metadata or {},
        )
        self.db.add(redaction)
        self.db.flush()

        self.log(
            actor=actor,
            action="redaction_performed",
            target=f"redaction:{redaction.id}",
            reason=f"Redacted {data_type}: {action_taken}",
            metadata=metadata or {},
        )

        return redaction

    def get_audit_trail(
        self,
        actor: Optional[str] = None,
        action: Optional[str] = None,
        target: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[AuditTrail]:
        query = select(AuditTrail).order_by(desc(AuditTrail.timestamp))
        if actor:
            query = query.where(AuditTrail.actor == actor)
        if action:
            query = query.where(AuditTrail.action == action)
        if target:
            query = query.where(AuditTrail.target == target)
        query = query.limit(limit).offset(offset)
        return self.db.execute(query).scalars().all()

    def get_redaction_events(
        self,
        data_type: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> List[RedactionEvent]:
        query = select(RedactionEvent).order_by(desc(RedactionEvent.timestamp))
        if data_type:
            query = query.where(RedactionEvent.data_type == data_type)
        query = query.limit(limit).offset(offset)
        return self.db.execute(query).scalars().all()

    def verify_integrity(self, since: Optional[datetime] = None) -> Dict[str, Any]:
        query = select(AuditTrail).order_by(AuditTrail.timestamp)
        if since:
            query = query.where(AuditTrail.timestamp >= since)
        entries = self.db.execute(query).scalars().all()

        gaps = []
        prev_ts = None
        for entry in entries:
            if prev_ts and (entry.timestamp - prev_ts).total_seconds() > 3600:
                gaps.append({
                    "gap_start": prev_ts.isoformat(),
                    "gap_end": entry.timestamp.isoformat(),
                    "duration_hours": (entry.timestamp - prev_ts).total_seconds() / 3600,
                })
            prev_ts = entry.timestamp

        return {
            "total_entries": len(entries),
            "gaps_over_1h": len(gaps),
            "gaps": gaps,
            "first_entry": entries[0].timestamp.isoformat() if entries else None,
            "last_entry": entries[-1].timestamp.isoformat() if entries else None,
        }


def get_audit_service(db: Session) -> AuditService:
    return AuditService(db)