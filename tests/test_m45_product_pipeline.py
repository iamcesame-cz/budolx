"""M5 tests: content pipeline stages (REQ-24/25/26)."""
import pytest

from app.services.product_pipeline import (
    PipelineError, start_product_research, submit_product_evaluation,
    start_validation_window, close_validation_window,
    get_product_validation_info, VALID_CLASSIFICATIONS,
)
from app.models.task import Task, TaskType, TaskStatus
from app.models.product import ProductRecord, ProductStatus


def _make_task(db):
    task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={"query": "q"}, dependencies=[])
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


# ─── Stage 1: product research ─────────────────────────────────────

def test_start_product_research_creates_product(db):
    task = _make_task(db)
    task = start_product_research(db, task, {"name": "Gadget X", "category": "electronics", "track": "GLOBAL"})
    assert task.status == TaskStatus.IN_PROGRESS
    assert task.output["product_id"] == 1
    product = db.get(ProductRecord, task.output["product_id"])
    assert product.name == "Gadget X"
    assert product.status == ProductStatus.DISCOVERED


# ─── Stage 2: structured evaluation (REQ-24) ────────────────────────

def test_evaluation_with_evidence_accepted(db):
    task = _make_task(db)
    task = start_product_research(db, task, {"name": "Gadget Y", "category": "electronics", "track": "GLOBAL"})
    pid = task.output["product_id"]
    task = submit_product_evaluation(db, task, pid, [
        {"criterion": "audience demand", "score": "high", "evidence_refs": ["ref1"], "classification": "Continue", "reason": "strong search trend"},
    ])
    assert task.output["evaluations"] == 1


def test_evaluation_without_evidence_rejected(db):
    task = _make_task(db)
    task = start_product_research(db, task, {"name": "Gadget Z", "category": "electronics", "track": "GLOBAL"})
    pid = task.output["product_id"]
    with pytest.raises(PipelineError):
        submit_product_evaluation(db, task, pid, [
            {"criterion": "audience demand", "score": "high", "evidence_refs": [], "classification": "Continue"},
        ])


# ─── Stage 3: 30-day validation window (REQ-25) ──────────────────────

def test_window_start_sets_timestamp_and_days(db):
    task = _make_task(db)
    task = start_product_research(db, task, {"name": "Gadget W", "category": "electronics", "track": "GLOBAL"})
    pid = task.output["product_id"]
    submit_product_evaluation(db, task, pid, [
        {"criterion": "quality", "score": "high", "evidence_refs": ["r"], "classification": "Continue"},
    ])
    task = start_validation_window(db, task, pid, window_days=30)
    assert "window_started_at" in task.output
    assert task.output["window_days"] == 30


# ─── Stage 4: evidence-based classification (REQ-26) ───────────────

def test_close_window_classifies_continue(db):
    task = _make_task(db)
    task = start_product_research(db, task, {"name": "Gadget V", "category": "electronics", "track": "GLOBAL"})
    pid = task.output["product_id"]
    submit_product_evaluation(db, task, pid, [
        {"criterion": "quality", "score": "high", "evidence_refs": ["r"], "classification": "Continue"},
    ])
    start_validation_window(db, task, pid)
    task = close_validation_window(db, task, pid, [
        {"criterion": "conversion", "classification": "Continue", "evidence_refs": ["conv-1"], "score": "high"},
    ], final_notes="Strong conversion evidence")
    assert task.output["classification"] == "Continue"
    product = db.get(ProductRecord, pid)
    assert product.status == ProductStatus.APPROVED


def test_close_window_classifies_retire_only_with_evidence(db):
    task = _make_task(db)
    task = start_product_research(db, task, {"name": "Gadget U", "category": "electronics", "track": "GLOBAL"})
    pid = task.output["product_id"]
    submit_product_evaluation(db, task, pid, [
        {"criterion": "seller trust", "score": "reject", "evidence_refs": ["st-1"], "classification": "Retire", "reason": "high complaint rate"},
    ])
    start_validation_window(db, task, pid)
    task = close_validation_window(db, task, pid, [
        {"criterion": "seller trust", "classification": "Retire", "evidence_refs": ["st-2"], "score": "reject"},
    ], final_notes="Serious complaint volume")
    assert task.output["classification"] == "Retire"
    product = db.get(ProductRecord, pid)
    assert product.status == ProductStatus.REJECTED


def test_close_window_rejects_invalid_classification(db):
    task = _make_task(db)
    task = start_product_research(db, task, {"name": "Gadget T", "category": "electronics", "track": "GLOBAL"})
    pid = task.output["product_id"]
    submit_product_evaluation(db, task, pid, [
        {"criterion": "quality", "score": "high", "evidence_refs": ["r"], "classification": "Continue"},
    ])
    start_validation_window(db, task, pid)
    with pytest.raises(PipelineError):
        close_validation_window(db, task, pid, [
            {"criterion": "conversion", "classification": "Proceed", "evidence_refs": ["x"], "score": "high"},
        ], final_notes="n/a")


def test_close_window_rejects_evidence_without_refs(db):
    task = _make_task(db)
    task = start_product_research(db, task, {"name": "Gadget S", "category": "electronics", "track": "GLOBAL"})
    pid = task.output["product_id"]
    submit_product_evaluation(db, task, pid, [
        {"criterion": "quality", "score": "high", "evidence_refs": ["r"], "classification": "Continue"},
    ])
    start_validation_window(db, task, pid)
    with pytest.raises(PipelineError):
        close_validation_window(db, task, pid, [
            {"criterion": "conversion", "classification": "Continue", "evidence_refs": [], "score": "high"},
        ], final_notes="n/a")


# ─── Validation info query ──────────────────────────────────────────

def test_get_product_validation_info_returns_evaluations(db):
    task = _make_task(db)
    task = start_product_research(db, task, {"name": "Gadget R", "category": "electronics", "track": "GLOBAL"})
    pid = task.output["product_id"]
    submit_product_evaluation(db, task, pid, [
        {"criterion": "quality", "score": "high", "evidence_refs": ["r1"], "classification": "Continue"},
    ])
    info = get_product_validation_info(db, pid)
    assert info["name"] == "Gadget R"
    assert len(info["evaluations"]) == 1
    assert info["evaluations"][0]["criterion"] == "quality"


def test_valid_classifications_set():
    assert VALID_CLASSIFICATIONS == {"Continue", "Retest", "Pause", "Retire"}
