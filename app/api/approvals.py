from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.core.database import get_db
from app.models.approval import Approval, ApprovalTier, ApprovalDecision
from pydantic import BaseModel


router = APIRouter()


class ApprovalCreate(BaseModel):
    task_id: int
    tier: ApprovalTier
    action_summary: str
    metadata: dict = {}


class ApprovalDecisionRequest(BaseModel):
    decision: ApprovalDecision
    owner: str
    decision_reason: Optional[str] = None


class ApprovalResponse(BaseModel):
    id: int
    task_id: int
    tier: ApprovalTier
    action_summary: str
    decision: ApprovalDecision
    owner: Optional[str]
    decision_reason: Optional[str]
    decided_at: Optional[str]
    metadata: dict
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


@router.post("", response_model=ApprovalResponse, status_code=201)
def create_approval(approval: ApprovalCreate, db: Session = Depends(get_db)):
    db_approval = Approval(**approval.model_dump())
    db.add(db_approval)
    db.commit()
    db.refresh(db_approval)
    return db_approval


@router.get("", response_model=List[ApprovalResponse])
def list_approvals(
    task_id: Optional[int] = Query(None),
    tier: Optional[ApprovalTier] = Query(None),
    decision: Optional[ApprovalDecision] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = select(Approval)
    if task_id:
        query = query.where(Approval.task_id == task_id)
    if tier:
        query = query.where(Approval.tier == tier)
    if decision:
        query = query.where(Approval.decision == decision)
    query = query.order_by(Approval.created_at.desc()).limit(limit).offset(offset)
    return db.execute(query).scalars().all()


@router.get("/{approval_id}", response_model=ApprovalResponse)
def get_approval(approval_id: int, db: Session = Depends(get_db)):
    approval = db.get(Approval, approval_id)
    if not approval:
        raise HTTPException(status_code=404, detail="Approval not found")
    return approval


@router.post("/{approval_id}/decide", response_model=ApprovalResponse)
def decide_approval(approval_id: int, decision_req: ApprovalDecisionRequest, db: Session = Depends(get_db)):
    approval = db.get(Approval, approval_id)
    if not approval:
        raise HTTPException(status_code=404, detail="Approval not found")
    if approval.decision != ApprovalDecision.PENDING:
        raise HTTPException(status_code=400, detail="Approval already decided")

    from datetime import datetime
    approval.decision = decision_req.decision
    approval.owner = decision_req.owner
    approval.decision_reason = decision_req.decision_reason
    approval.decided_at = datetime.utcnow()
    db.commit()
    db.refresh(approval)
    return approval