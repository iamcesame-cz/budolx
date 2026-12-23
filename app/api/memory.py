from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.core.database import get_db
from app.models.memory import MemoryCore, MemoryOperational, MemoryLearning, KnowledgeRepo
from pydantic import BaseModel


router = APIRouter()


# Memory Core
class MemoryCoreCreate(BaseModel):
    key: str
    value: str
    approved_by: str
    metadata: dict = {}


class MemoryCoreUpdate(BaseModel):
    value: Optional[str] = None
    version: Optional[int] = None
    approved_by: Optional[str] = None
    metadata: Optional[dict] = None


class MemoryCoreResponse(BaseModel):
    id: int
    key: str
    value: str
    version: int
    approved_by: str
    approved_at: str
    metadata: dict

    class Config:
        from_attributes = True


# Memory Operational
class MemoryOperationalCreate(BaseModel):
    agent_id: str
    task_id: Optional[int] = None
    key: str
    value: str
    metadata: dict = {}


class MemoryOperationalResponse(BaseModel):
    id: int
    agent_id: str
    task_id: Optional[int]
    key: str
    value: str
    metadata: dict
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


# Memory Learning
class MemoryLearningCreate(BaseModel):
    experiment_id: str
    input: str
    output: str
    lesson: str
    verified: bool = False
    metadata: dict = {}


class MemoryLearningResponse(BaseModel):
    id: int
    experiment_id: str
    input: str
    output: str
    lesson: str
    verified: bool
    verified_by: Optional[str]
    verified_at: Optional[str]
    metadata: dict
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


# Knowledge Repo
class KnowledgeRepoCreate(BaseModel):
    topic: str
    content: str
    source_url: Optional[str] = None
    source_identifier: Optional[str] = None
    captured_at: Optional[str] = None
    verification_status: str = "unverified"
    verified_by: Optional[str] = None
    expires_at: Optional[str] = None
    metadata: dict = {}


class KnowledgeRepoResponse(BaseModel):
    id: int
    topic: str
    content: str
    source_url: Optional[str]
    source_identifier: Optional[str]
    captured_at: Optional[str]
    verification_status: str
    verified_by: Optional[str]
    verified_at: Optional[str]
    expires_at: Optional[str]
    metadata: dict
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


# Memory Core endpoints
@router.post("/core", response_model=MemoryCoreResponse, status_code=201)
def create_memory_core(memory: MemoryCoreCreate, db: Session = Depends(get_db)):
    existing = db.execute(select(MemoryCore).where(MemoryCore.key == memory.key)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="Key already exists in Core memory")
    db_mem = MemoryCore(**memory.model_dump())
    db.add(db_mem)
    db.commit()
    db.refresh(db_mem)
    return db_mem


@router.get("/core", response_model=List[MemoryCoreResponse])
def list_memory_core(limit: int = Query(50, le=100), offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    query = select(MemoryCore).order_by(MemoryCore.created_at.desc()).limit(limit).offset(offset)
    return db.execute(query).scalars().all()


@router.get("/core/{key}", response_model=MemoryCoreResponse)
def get_memory_core(key: str, db: Session = Depends(get_db)):
    mem = db.execute(select(MemoryCore).where(MemoryCore.key == key)).scalar_one_or_none()
    if not mem:
        raise HTTPException(status_code=404, detail="Memory not found")
    return mem


# Memory Operational endpoints
@router.post("/operational", response_model=MemoryOperationalResponse, status_code=201)
def create_memory_operational(memory: MemoryOperationalCreate, db: Session = Depends(get_db)):
    db_mem = MemoryOperational(**memory.model_dump())
    db.add(db_mem)
    db.commit()
    db.refresh(db_mem)
    return db_mem


@router.get("/operational", response_model=List[MemoryOperationalResponse])
def list_memory_operational(
    agent_id: Optional[str] = Query(None),
    task_id: Optional[int] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = select(MemoryOperational)
    if agent_id:
        query = query.where(MemoryOperational.agent_id == agent_id)
    if task_id:
        query = query.where(MemoryOperational.task_id == task_id)
    query = query.order_by(MemoryOperational.created_at.desc()).limit(limit).offset(offset)
    return db.execute(query).scalars().all()


# Memory Learning endpoints
@router.post("/learning", response_model=MemoryLearningResponse, status_code=201)
def create_memory_learning(memory: MemoryLearningCreate, db: Session = Depends(get_db)):
    db_mem = MemoryLearning(**memory.model_dump())
    db.add(db_mem)
    db.commit()
    db.refresh(db_mem)
    return db_mem


@router.get("/learning", response_model=List[MemoryLearningResponse])
def list_memory_learning(
    verified: Optional[bool] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = select(MemoryLearning)
    if verified is not None:
        query = query.where(MemoryLearning.verified == verified)
    query = query.order_by(MemoryLearning.created_at.desc()).limit(limit).offset(offset)
    return db.execute(query).scalars().all()


# Knowledge Repo endpoints
@router.post("/knowledge", response_model=KnowledgeRepoResponse, status_code=201)
def create_knowledge_repo(knowledge: KnowledgeRepoCreate, db: Session = Depends(get_db)):
    db_know = KnowledgeRepo(**knowledge.model_dump())
    db.add(db_know)
    db.commit()
    db.refresh(db_know)
    return db_know


@router.get("/knowledge", response_model=List[KnowledgeRepoResponse])
def list_knowledge_repo(
    topic: Optional[str] = Query(None),
    verified: Optional[bool] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = select(KnowledgeRepo)
    if topic:
        query = query.where(KnowledgeRepo.topic == topic)
    if verified is not None:
        query = query.where(KnowledgeRepo.verified_by.isnot(None) if verified else KnowledgeRepo.verified_by.is_(None))
    query = query.order_by(KnowledgeRepo.created_at.desc()).limit(limit).offset(offset)
    return db.execute(query).scalars().all()