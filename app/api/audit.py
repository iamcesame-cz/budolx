from typing import Optional, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.core.database import get_db
from app.models.audit import AuditTrail, RedactionEvent
from pydantic import BaseModel


router = APIRouter()


class AuditTrailResponse(BaseModel):
    id: int
    actor: str
    action: str
    target: Optional[str]
    reason: Optional[str]
    timestamp: str
    metadata: dict

    class Config:
        from_attributes = True


class RedactionEventResponse(BaseModel):
    id: int
    timestamp: str
    data_type: str
    action_taken: str
    metadata: dict

    class Config:
        from_attributes = True


@router.get("/trail", response_model=List[AuditTrailResponse])
def list_audit_trail(
    actor: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = select(AuditTrail)
    if actor:
        query = query.where(AuditTrail.actor == actor)
    if action:
        query = query.where(AuditTrail.action == action)
    query = query.order_by(AuditTrail.timestamp.desc()).limit(limit).offset(offset)
    return db.execute(query).scalars().all()


@router.get("/redactions", response_model=List[RedactionEventResponse])
def list_redaction_events(
    data_type: Optional[str] = Query(None),
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = select(RedactionEvent)
    if data_type:
        query = query.where(RedactionEvent.data_type == data_type)
    query = query.order_by(RedactionEvent.timestamp.desc()).limit(limit).offset(offset)
    return db.execute(query).scalars().all()


@router.get("/stats")
def get_audit_stats(db: Session = Depends(get_db)):
    total_audit = db.execute(select(AuditTrail)).scalars().all()
    total_redactions = db.execute(select(RedactionEvent)).scalars().all()
    return {
        "audit_trail_count": len(total_audit),
        "redaction_events_count": len(total_redactions),
    }