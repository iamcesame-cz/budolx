from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.core.database import get_db
from app.models.product import ProductRecord, ProductEvaluation, ProductStatus, Track, EvaluationScore
from pydantic import BaseModel


router = APIRouter()


class ProductCreate(BaseModel):
    name: str
    category: str
    track: Track
    commission_rate: Optional[float] = None
    commission_type: Optional[str] = None
    seller: Optional[str] = None
    affiliate_url: Optional[str] = None
    description: Optional[str] = None
    evidence_refs: list = []
    metadata: dict = {}


class ProductUpdate(BaseModel):
    status: Optional[ProductStatus] = None
    commission_rate: Optional[float] = None
    commission_type: Optional[str] = None
    seller: Optional[str] = None
    affiliate_url: Optional[str] = None
    description: Optional[str] = None
    evidence_refs: Optional[list] = None
    metadata: Optional[dict] = None


class ProductResponse(BaseModel):
    id: int
    name: str
    category: str
    track: Track
    status: ProductStatus
    commission_rate: Optional[float]
    commission_type: Optional[str]
    seller: Optional[str]
    affiliate_url: Optional[str]
    description: Optional[str]
    evidence_refs: list
    metadata: dict
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class EvaluationCreate(BaseModel):
    product_id: int
    score: EvaluationScore
    classification: str
    reason: str
    evaluator: str
    metadata: dict = {}


class EvaluationResponse(BaseModel):
    id: int
    product_id: int
    score: EvaluationScore
    classification: str
    reason: str
    evaluator: str
    evaluation_date: str
    metadata: dict

    class Config:
        from_attributes = True


@router.post("", response_model=ProductResponse, status_code=201)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    db_product = ProductRecord(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@router.get("", response_model=List[ProductResponse])
def list_products(
    status: Optional[ProductStatus] = Query(None),
    track: Optional[Track] = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = select(ProductRecord)
    if status:
        query = query.where(ProductRecord.status == status)
    if track:
        query = query.where(ProductRecord.track == track)
    query = query.order_by(ProductRecord.created_at.desc()).limit(limit).offset(offset)
    return db.execute(query).scalars().all()


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(ProductRecord, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, product_update: ProductUpdate, db: Session = Depends(get_db)):
    product = db.get(ProductRecord, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    for field, value in product_update.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


@router.post("/{product_id}/evaluations", response_model=EvaluationResponse, status_code=201)
def create_evaluation(product_id: int, evaluation: EvaluationCreate, db: Session = Depends(get_db)):
    product = db.get(ProductRecord, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db_eval = ProductEvaluation(**evaluation.model_dump())
    db.add(db_eval)
    db.commit()
    db.refresh(db_eval)
    return db_eval


@router.get("/{product_id}/evaluations", response_model=List[EvaluationResponse])
def list_evaluations(product_id: int, db: Session = Depends(get_db)):
    product = db.get(ProductRecord, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product.evaluations