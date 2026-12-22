from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, String, Text, JSON, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin


class AgentAction(Base, TimestampMixin):
    __tablename__ = "agent_actions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    agent_role: Mapped[str] = mapped_column(String(100), nullable=False)
    task_id: Mapped[int] = mapped_column(ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    input_ref: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    output_ref: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    metadata: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    task = relationship("Task", back_populates="agent_actions")

    def __repr__(self) -> str:
        return f"<AgentAction(id={self.id}, agent_role={self.agent_role}, task_id={self.task_id})>"