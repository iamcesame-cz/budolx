from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, Header
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.memory import get_memory_service, MemoryWriteResult, VerificationResult
from app.models.memory import MemoryCore, MemoryOperational, MemoryLearning, KnowledgeRepo
from pydantic import BaseModel


router = APIRouter()

# Actor extraction: in V1, pass via header; auth will wire this later
def get_actor(x_actor: Optional[str] = Header(None, alias="X-Actor")) -> str:
    return x_actor or "owner"


def to_core_response(mem: MemoryCore) -> "MemoryCoreResponse":
    return MemoryCoreResponse(
        id=mem.id,
        key=mem.key,
        value=mem.value,
        version=mem.version,
        approved_by=mem.approved_by,
        approved_at=mem.approved_at.isoformat() if mem.approved_at else "",
        metadata=mem.metadata or {},
    )


def to_operational_response(mem: MemoryOperational) -> "MemoryOperationalResponse":
    return MemoryOperationalResponse(
        id=mem.id,
        agent_id=mem.agent_id,
        task_id=mem.task_id,
        key=mem.key,
        value=mem.value,
        metadata=mem.metadata or {},
        created_at=mem.created_at.isoformat() if mem.created_at else "",
        updated_at=mem.updated_at.isoformat() if mem.updated_at else "",
    )


def to_learning_response(mem: MemoryLearning) -> "MemoryLearningResponse":
    return MemoryLearningResponse(
        id=mem.id,
        experiment_id=mem.experiment_id,
        input=mem.input,
        output=mem.output,
        lesson=mem.lesson,
        verified=mem.verified,
        verified_by=mem.verified_by,
        verified_at=mem.verified_at.isoformat() if mem.verified_at else None,
        metadata=mem.metadata or {},
        created_at=mem.created_at.isoformat() if mem.created_at else "",
        updated_at=mem.updated_at.isoformat() if mem.updated_at else "",
    )


def to_knowledge_response(mem: KnowledgeRepo) -> "KnowledgeRepoResponse":
    return KnowledgeRepoResponse(
        id=mem.id,
        topic=mem.topic,
        content=mem.content,
        source_url=mem.source_url,
        source_identifier=mem.source_identifier,
        captured_at=mem.captured_at.isoformat() if mem.captured_at else None,
        verification_status=mem.verification_status,
        verified_by=mem.verified_by,
        verified_at=mem.verified_at.isoformat() if mem.verified_at else None,
        expires_at=mem.expires_at.isoformat() if mem.expires_at else None,
        metadata=mem.metadata or {},
        created_at=mem.created_at.isoformat() if mem.created_at else "",
        updated_at=mem.updated_at.isoformat() if mem.updated_at else "",
    )


# Memory Core
class MemoryCoreCreate(BaseModel):
    key: str
    value: str
    metadata: dict = {}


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
    metadata: dict = {}


class MemoryLearningVerify(BaseModel):
    verifier: str = "owner"


class MemoryLearningPromote(BaseModel):
    actor: str = "owner"
    key: Optional[str] = None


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
    expires_at: Optional[str] = None
    metadata: dict = {}


class KnowledgeRepoVerify(BaseModel):
    verifier: str = "owner"


class KnowledgeRepoRevalidate(BaseModel):
    actor: str = "owner"
    new_expires_at: Optional[str] = None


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


class KnowledgeProvenanceResponse(BaseModel):
    id: int
    topic: str
    source_url: Optional[str]
    source_identifier: Optional[str]
    captured_at: Optional[str]
    verification_status: str
    verified_by: Optional[str]
    verified_at: Optional[str]
    expires_at: Optional[str]


# ==================== CORE ENDPOINTS ====================

@router.post("/core", response_model=MemoryCoreResponse, status_code=201)
def create_memory_core(memory: MemoryCoreCreate, actor: str = Depends(get_actor), db: Session = Depends(get_db)):
    service = get_memory_service(db)
    result: MemoryWriteResult = service.write_core(memory.key, memory.value, actor, memory.metadata)
    if not result.success:
        raise HTTPException(status_code=403, detail=result.error or "Core write denied")
    mem = db.get(MemoryCore, result.memory_id)
    return to_core_response(mem)


@router.get("/core", response_model=List[MemoryCoreResponse])
def list_memory_core(limit: int = Query(50, le=100), offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    service = get_memory_service(db)
    mems = service.list_core(limit, offset)
    return [to_core_response(m) for m in mems]


@router.get("/core/{key}", response_model=MemoryCoreResponse)
def get_memory_core(key: str, db: Session = Depends(get_db)):
    service = get_memory_service(db)
    value = service.read_core(key)
    if value is None:
        raise HTTPException(status_code=404, detail="Memory not found")
    # Need full record for response
    mem = db.execute(select(MemoryCore).where(MemoryCore.key == key)).scalar_one()
    return to_core_response(mem)


# ==================== OPERATIONAL ENDPOINTS ====================

@router.post("/operational", response_model=MemoryOperationalResponse, status_code=201)
def create_memory_operational(memory: MemoryOperationalCreate, actor: str = Depends(get_actor), db: Session = Depends(get_db)):
    service = get_memory_service(db)
    # actor is the agent_id for operational memory
    result: MemoryWriteResult = service.write_operational(memory.agent_id, memory.key, memory.value, memory.task_id, memory.metadata)
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error or "Operational write failed")
    mem = db.get(MemoryOperational, result.memory_id)
    return to_operational_response(mem)


@router.get("/operational", response_model=List[MemoryOperationalResponse])
def list_memory_operational(
    agent_id: Optional[str] = Query(None),
    task_id: Optional[int] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    service = get_memory_service(db)
    mems = service.list_operational(agent_id, task_id, limit, offset)
    return [to_operational_response(m) for m in mems]


@router.get("/operational/{agent_id}/{key}", response_model=MemoryOperationalResponse)
def get_memory_operational(agent_id: str, key: str, task_id: Optional[int] = Query(None), db: Session = Depends(get_db)):
    service = get_memory_service(db)
    value = service.read_operational(agent_id, key, task_id)
    if value is None:
        raise HTTPException(status_code=404, detail="Memory not found")
    # Get the latest matching record
    from sqlalchemy import select, and_, desc
    query = select(MemoryOperational).where(and_(MemoryOperational.agent_id == agent_id, MemoryOperational.key == key))
    if task_id:
        query = query.where(MemoryOperational.task_id == task_id)
    query = query.order_by(desc(MemoryOperational.created_at))
    mem = db.execute(query).scalar_one_or_none()
    if not mem:
        raise HTTPException(status_code=404, detail="Memory not found")
    return to_operational_response(mem)


# ==================== LEARNING ENDPOINTS ====================

@router.post("/learning", response_model=MemoryLearningResponse, status_code=201)
def create_memory_learning(memory: MemoryLearningCreate, actor: str = Depends(get_actor), db: Session = Depends(get_db)):
    service = get_memory_service(db)
    result: MemoryWriteResult = service.write_learning(memory.experiment_id, memory.input, memory.output, memory.lesson, actor, memory.metadata)
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error or "Learning write failed")
    mem = db.get(MemoryLearning, result.memory_id)
    return to_learning_response(mem)


@router.get("/learning", response_model=List[MemoryLearningResponse])
def list_memory_learning(
    verified: Optional[bool] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    service = get_memory_service(db)
    mems = service.list_learning(verified, limit, offset)
    return [to_learning_response(m) for m in mems]


@router.post("/learning/{learning_id}/verify", response_model=MemoryLearningResponse)
def verify_memory_learning(learning_id: int, payload: MemoryLearningVerify, actor: str = Depends(get_actor), db: Session = Depends(get_db)):
    service = get_memory_service(db)
    result: VerificationResult = service.verify_learning(learning_id, payload.verifier)
    if not result.success:
        raise HTTPException(status_code=403 if "Owner" in (result.error or "") else 404, detail=result.error or "Verification failed")
    mem = db.get(MemoryLearning, learning_id)
    return to_learning_response(mem)


@router.post("/learning/{learning_id}/promote", response_model=MemoryLearningResponse)
def promote_memory_learning(learning_id: int, payload: MemoryLearningPromote, actor: str = Depends(get_actor), db: Session = Depends(get_db)):
    service = get_memory_service(db)
    result: VerificationResult = service.promote_learning_to_core(learning_id, payload.actor, payload.key)
    if not result.success:
        raise HTTPException(status_code=403 if "Owner" in (result.error or "") else 404, detail=result.error or "Promotion failed")
    mem = db.get(MemoryLearning, learning_id)
    return to_learning_response(mem)


# ==================== KNOWLEDGE REPO ENDPOINTS ====================

@router.post("/knowledge", response_model=KnowledgeRepoResponse, status_code=201)
def create_knowledge_repo(knowledge: KnowledgeRepoCreate, actor: str = Depends(get_actor), db: Session = Depends(get_db)):
    service = get_memory_service(db)
    captured_at = None
    if knowledge.captured_at:
        try:
            captured_at = datetime.fromisoformat(knowledge.captured_at)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid captured_at format (use ISO 8601)")
    expires_at = None
    if knowledge.expires_at:
        try:
            expires_at = datetime.fromisoformat(knowledge.expires_at)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid expires_at format (use ISO 8601)")

    result: MemoryWriteResult = service.write_knowledge(
        knowledge.topic, knowledge.content, actor,
        source_url=knowledge.source_url,
        source_identifier=knowledge.source_identifier,
        captured_at=captured_at,
        metadata=knowledge.metadata,
        expires_at=expires_at,
    )
    if not result.success:
        raise HTTPException(status_code=403, detail=result.error or "Knowledge write denied")
    mem = db.get(KnowledgeRepo, result.memory_id)
    return to_knowledge_response(mem)


@router.get("/knowledge", response_model=List[KnowledgeRepoResponse])
def list_knowledge_repo(
    topic: Optional[str] = Query(None),
    verified: Optional[bool] = Query(None),
    verification_status: Optional[str] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    service = get_memory_service(db)
    mems = service.list_knowledge(topic, verified, verification_status, limit, offset)
    return [to_knowledge_response(m) for m in mems]


@router.post("/knowledge/{knowledge_id}/verify", response_model=KnowledgeRepoResponse)
def verify_knowledge_repo(knowledge_id: int, payload: KnowledgeRepoVerify, actor: str = Depends(get_actor), db: Session = Depends(get_db)):
    service = get_memory_service(db)
    result: VerificationResult = service.verify_knowledge(knowledge_id, payload.verifier)
    if not result.success:
        raise HTTPException(status_code=403 if "Owner" in (result.error or "") else 404, detail=result.error or "Verification failed")
    mem = db.get(KnowledgeRepo, knowledge_id)
    return to_knowledge_response(mem)


@router.post("/knowledge/{knowledge_id}/revalidate", response_model=KnowledgeRepoResponse)
def revalidate_knowledge_repo(knowledge_id: int, payload: KnowledgeRepoRevalidate, actor: str = Depends(get_actor), db: Session = Depends(get_db)):
    service = get_memory_service(db)
    new_expires_at = None
    if payload.new_expires_at:
        try:
            new_expires_at = datetime.fromisoformat(payload.new_expires_at)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid new_expires_at format (use ISO 8601)")

    result: VerificationResult = service.revalidate_knowledge(knowledge_id, payload.actor, new_expires_at)
    if not result.success:
        raise HTTPException(status_code=403 if "Owner" in (result.error or "") else 404, detail=result.error or "Revalidation failed")
    mem = db.get(KnowledgeRepo, knowledge_id)
    return to_knowledge_response(mem)


@router.get("/knowledge/{knowledge_id}/provenance", response_model=KnowledgeProvenanceResponse)
def get_knowledge_provenance(knowledge_id: int, db: Session = Depends(get_db)):
    service = get_memory_service(db)
    prov = service.get_knowledge_provenance(knowledge_id)
    if not prov:
        raise HTTPException(status_code=404, detail="Knowledge entry not found")
    # Convert datetime to ISO strings for response
    return KnowledgeProvenanceResponse(
        id=prov["id"],
        topic=prov["topic"],
        source_url=prov["source_url"],
        source_identifier=prov["source_identifier"],
        captured_at=prov["captured_at"].isoformat() if prov["captured_at"] else None,
        verification_status=prov["verification_status"],
        verified_by=prov["verified_by"],
        verified_at=prov["verified_at"].isoformat() if prov["verified_at"] else None,
        expires_at=prov["expires_at"].isoformat() if prov["expires_at"] else None,
    )