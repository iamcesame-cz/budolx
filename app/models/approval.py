from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional
from sqlalchemy import DateTime, Enum, String, Text, JSON, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin


class ApprovalTier(PyEnum):
    TIER_1 = 1  # Read-only
    TIER_2 = 2  # Low-risk internal
    TIER_3 = 3  # Reversible operational
    TIER_4 = 4  # External actions (publish, communicate)
    TIER_5 = 5  # Financial actions (spend, paid services)
    TIER_6 = 6  # High-risk (security, critical config)
    TIER_7 = 7  # Critical system changes (deploy, core engine)


class ApprovalDecision(PyEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    AUTO_APPROVED = "auto_approved"  # For tiers 1-3


class Approval(Base, TimestampMixin):
    __tablename__ = "approvals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    tier: Mapped[ApprovalTier] = mapped_column(Enum(ApprovalTier), nullable=False)
    action_summary: Mapped[str] = mapped_column(Text, nullable=False)
    decision: Mapped[ApprovalDecision] = mapped_column(Enum(ApprovalDecision), default=ApprovalDecision.PENDING, nullable=False)
    owner: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    decision_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    decided_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    metadata: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    task = relationship("Task", back_populates="approvals")

    def __repr__(self) -> str:
        return f"<Approval(id={self.id}, task_id={self.task_id}, tier={self.tier.value}, decision={self.decision.value})>"