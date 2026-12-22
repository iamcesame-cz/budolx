from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional
from sqlalchemy import DateTime, Enum, String, Text, JSON, ForeignKey, Numeric, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin


class ProductStatus(PyEnum):
    DISCOVERED = "discovered"
    RESEARCHING = "researching"
    EVALUATING = "evaluating"
    APPROVED = "approved"
    REJECTED = "rejected"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class Track(PyEnum):
    GLOBAL = "global"
    PH = "ph"


class ProductRecord(Base, TimestampMixin):
    __tablename__ = "product_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    track: Mapped[Track] = mapped_column(Enum(Track), nullable=False)
    status: Mapped[ProductStatus] = mapped_column(Enum(ProductStatus), default=ProductStatus.DISCOVERED, nullable=False)
    commission_rate: Mapped[Optional[float]] = mapped_column(Numeric(5, 2), nullable=True)
    commission_type: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    seller: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    affiliate_url: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)
    evidence_refs: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    metadata: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    evaluations = relationship("ProductEvaluation", back_populates="product", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<ProductRecord(id={self.id}, name={self.name}, track={self.track.value})>"


class EvaluationScore(PyEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    REJECT = "reject"


class ProductEvaluation(Base, TimestampMixin):
    __tablename__ = "product_evaluations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("product_records.id", ondelete="CASCADE"), nullable=False)
    score: Mapped[EvaluationScore] = mapped_column(Enum(EvaluationScore), nullable=False)
    classification: Mapped[str] = mapped_column(String(100), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    evaluator: Mapped[str] = mapped_column(String(100), nullable=False)
    evaluation_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    metadata: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    product = relationship("ProductRecord", back_populates="evaluations")

    def __repr__(self) -> str:
        return f"<ProductEvaluation(id={self.id}, product_id={self.product_id}, score={self.score.value})>"