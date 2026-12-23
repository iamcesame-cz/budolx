from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional
from sqlalchemy import DateTime, Enum, String, Text, JSON, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin


class TaskStatus(PyEnum):
    NEW = "NEW"
    IN_PROGRESS = "IN_PROGRESS"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    APPROVED = "APPROVED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
    CANCELLED = "CANCELLED"


class TaskType(PyEnum):
    PRODUCT_RESEARCH = "PRODUCT_RESEARCH"
    PRODUCT_EVALUATION = "PRODUCT_EVALUATION"
    CONTENT_CREATION = "CONTENT_CREATION"
    CREATIVE_PRODUCTION = "CREATIVE_PRODUCTION"
    QUALITY_REVIEW = "QUALITY_REVIEW"
    COMPLIANCE_REVIEW = "COMPLIANCE_REVIEW"
    PUBLICATION = "PUBLICATION"
    MEMORY_OPERATION = "MEMORY_OPERATION"
    SYSTEM = "SYSTEM"


class Task(Base, TimestampMixin):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    type: Mapped[TaskType] = mapped_column(Enum(TaskType), nullable=False)
    status: Mapped[TaskStatus] = mapped_column(Enum(TaskStatus), default=TaskStatus.NEW, nullable=False)
    input: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    output: Mapped[Optional[dict]] = mapped_column(JSON, default=None, nullable=True)
    dependencies: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    current_agent: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    agent_actions = relationship("AgentAction", back_populates="task", cascade="all, delete-orphan")
    approvals = relationship("Approval", back_populates="task", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Task(id={self.id}, type={self.type.value}, status={self.status.value})>"