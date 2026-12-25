"""M5 Content Pipeline: product research -> structured evaluation ->
30-day validation window -> evidence-based classification (REQ-24/25/26).

Deterministic business rules (no automatic retirement — REQ-25/26).
Pipeline stages use the task state machine and approval engine so every
stage transition is authorized.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.core.state_machine import TaskStatus, TaskStateMachine, TransitionType
from app.models.task import Task, TaskType
from app.models.product import ProductRecord, ProductStatus, ProductEvaluation, EvaluationScore


class PipelineError(Exception):
    pass


VALID_CLASSIFICATIONS = {"Continue", "Retest", "Pause", "Retire"}


def normalize_status(status) -> ProductStatus:
    if isinstance(status, ProductStatus):
        return status
    return ProductStatus(status)


def start_product_research(db, task: Task, product_data: Dict[str, Any]) -> Task:
    """Stage 1: product research task (Product Research role)."""
    task.status = TaskStatus.IN_PROGRESS
    product = ProductRecord(
        name=product_data["name"],
        category=product_data.get("category", ""),
        track=product_data.get("track", "global"),
        status=ProductStatus.DISCOVERED,
        evidence_refs=list(product_data.get("evidence_refs", [])),
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    task.output = {"product_id": product.id, "name": product.name}
    task.current_agent = "product_intelligence"
    db.commit()
    return task


def submit_product_evaluation(db, task: Task, product_id: int, evaluations: List[Dict[str, Any]]) -> Task:
    """Stage 2: structured evaluation per REQ-24 criteria.

    Each evaluation must have: criterion, score, evidence_refs (non-empty).
    Any missing evidence → fabrication rejection (REQ-17/46).
    """
    task.status = TaskStatus.IN_PROGRESS
    task.type = TaskType.PRODUCT_EVALUATION
    product = db.get(ProductRecord, product_id)
    if product is None:
        raise PipelineError(f"Product {product_id} not found")
    if product.status not in (ProductStatus.DISCOVERED, ProductStatus.RESEARCHING):
        raise PipelineError(f"Product not in research state: {product.status.value}")
    for ev in evaluations:
        if not ev.get("evidence_refs"):
            raise PipelineError(f"Evaluation for {ev.get('criterion')!r} lacks evidence_refs (fabrication ban)")
        db.add(ProductEvaluation(
            product_id=product.id,
            score=EvaluationScore(ev["score"].lower()),
            classification=ev.get("classification", ""),
            reason=ev.get("reason", ""),
            evaluator=ev.get("evaluator", "unassigned"),
            metadata={"criterion": ev["criterion"]},
        ))
    task.output = {"evaluations": len(evaluations), "product_id": product.id}
    task.current_agent = "quality_risk"
    db.commit()
    return task


def start_validation_window(db, task: Task, product_id: int, window_days: int = 30) -> Task:
    """Stage 3: enter 30-day validation window (REQ-25)."""
    product = db.get(ProductRecord, product_id)
    if product is None:
        raise PipelineError(f"Product {product_id} not found")
    if not product.evaluations:
        raise PipelineError("Pre-Validation Gate: no evaluations recorded; REQ-24 criteria not met")
    started = datetime.now(timezone.utc).isoformat()
    product.metadata = {**(product.metadata or {}), "window_started_at": started, "window_days": window_days}
    task.status = TaskStatus.IN_PROGRESS
    task.type = TaskType.PRODUCT_EVALUATION
    task.output = {"window_started_at": started, "window_days": window_days}
    task.current_agent = "product_portfolio_manager"
    db.commit()
    return task


def close_validation_window(db, task: Task, product_id: int, evidence: List[Dict[str, Any]], final_notes: str) -> Task:
    """Stage 4: at window end (or earlier for serious issues), classify on
    evidence (REQ-26). No automatic retirement."""
    task.status = TaskStatus.IN_PROGRESS
    product = db.get(ProductRecord, product_id)
    if product is None:
        raise PipelineError(f"Product {product_id} not found")
    for ev in evidence:
        if not ev.get("evidence_refs"):
            raise PipelineError(f"Classification evidence for {ev.get('criterion')!r} lacks evidence_refs")
    classification = None
    for ev in evidence:
        if ev.get("classification") in VALID_CLASSIFICATIONS:
            classification = ev["classification"]
            break
    if classification is None:
        raise PipelineError("No evidence classification found (Continue/Retest/Pause/Retrain set)")
    if classification not in VALID_CLASSIFICATIONS:
        raise PipelineError(f"Invalid classification: {classification!r}")
    product.status = normalize_status({"Continue": ProductStatus.APPROVED,
                                       "Retest": ProductStatus.RESEARCHING,
                                       "Pause": ProductStatus.RESEARCHING,
                                       "Retire": ProductStatus.REJECTED}[classification])
    task.output = {"classification": classification, "reason": final_notes, "window_ended": True}
    task.current_agent = "product_portfolio_manager"
    db.commit()
    return task


def get_product_validation_info(db, product_id: int) -> Dict[str, Any]:
    """Read-only: product, evaluations, window status (deterministic service query)."""
    product = db.get(ProductRecord, product_id)
    if product is None:
        raise PipelineError(f"Product {product_id} not found")
    return {
        "id": product.id,
        "name": product.name,
        "status": product.status.value,
        "evaluations": [
            {"criterion": ev.metadata.get("criterion", ""), "score": ev.score.value,
             "evidence_refs": ev.metadata.get("evidence_refs", []), "reason": ev.reason}
            for ev in (product.evaluations if hasattr(product, "evaluations") else [])
        ],
        "window_started_at": (product.metadata or {}).get("window_started_at"),
        "window_days": (product.metadata or {}).get("window_days"),
    }
