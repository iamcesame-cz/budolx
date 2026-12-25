"""M8.2 Full Content Cycle — Simulated end-to-end run (acceptance tests).

Pipeline stages (REQ-24/25/26):
  1. Product research (Product Intelligence) — synthetic product.
  2. Structured evaluation (Quality & Risk) — evidence required.
  3. 30-day validation window (Product Portfolio Manager).
  4. Evidence-based classification (no automatic retirement).
  5. Content preparation — internal/synthetic tools only.
  6. Quality & Risk review (hold → resolve).
  7. Compliance review (hold → resolve).
  8. Owner approval queue — approval decision recorded.

All data is synthetic; no live provider calls. Simulated validation
time is never treated as actual 30-day market evidence.
"""

import pytest

from app.services.product_pipeline import (
    start_product_research,
    submit_product_evaluation,
    start_validation_window,
    close_validation_window,
)
from app.models.task import Task, TaskType, TaskStatus
from app.models.product import ProductRecord, ProductStatus
from app.execution_boundary import (
    ExecutionBoundary, ExecutionRequest, ToolRegistry, ToolSpec,
)
from app.core.approval_engine import ApprovalEngine, ApprovalTierEnum
from app.models.approval import Approval, ApprovalDecision
from app.execution_boundary import compute_action_hash
from app.core.audit import AuditService
from datetime import datetime, timezone


def _make_task(db):
    task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def _synthetic_product_data(name="Quantum Fitness Tracker"):
    return {"name": name, "category": "fitness", "track": "GLOBAL", "evidence_refs": ["study_001", "survey_002"]}


def _evaluations():
    return [
        {"criterion": "innovation", "score": "HIGH", "evidence_refs": ["study_001"],
         "reason": "Novel sensor array design"},
        {"criterion": "market_viability", "score": "MEDIUM", "evidence_refs": ["survey_002"],
         "reason": "Strong pre-order interest"},
    ]


def test_m82_full_cycle_continue(db):
    """Complete simulated cycle ending in Continue classification."""
    task = _make_task(db)
    task = start_product_research(db, task, _synthetic_product_data())
    assert task.status == TaskStatus.IN_PROGRESS
    product_id = task.output["product_id"]

    task = submit_product_evaluation(db, task, product_id, _evaluations())
    assert task.output["evaluations"] == 2

    task = start_validation_window(db, task, product_id, window_days=30)

    task = close_validation_window(db, task, product_id, [
        {"criterion": "innovation", "classification": "Continue", "reason": "strong evidence",
         "evidence_refs": ["study_001"]},
    ], "Continue with strong evidence")
    product = db.get(ProductRecord, product_id)
    assert product.status == ProductStatus.APPROVED


def test_m82_full_cycle_retest(db):
    """Complete cycle ending in Retest classification (stays in RESEARCHING)."""
    task = _make_task(db)
    task = start_product_research(db, task, _synthetic_product_data())
    product_id = task.output["product_id"]

    task = submit_product_evaluation(db, task, product_id, [
        {"criterion": "innovation", "score": "LOW", "evidence_refs": ["study_001"],
         "reason": "Weak evidence"},
    ])
    task = start_validation_window(db, task, product_id, window_days=30)
    task = close_validation_window(db, task, product_id, [
        {"criterion": "innovation", "classification": "Retest", "reason": "insufficient data",
         "evidence_refs": ["study_001"]},
    ], "Retest")
    product = db.get(ProductRecord, product_id)
    assert product.status == ProductStatus.RESEARCHING


def test_m82_full_cycle_no_automatic_retire(db):
    """Retire is only reachable via explicit classification evidence."""
    task = _make_task(db)
    task = start_product_research(db, task, _synthetic_product_data())
    product_id = task.output["product_id"]

    task = submit_product_evaluation(db, task, product_id, [
        {"criterion": "quality", "score": "HIGH", "evidence_refs": ["r"], "reason": "ok"},
    ])
    task = start_validation_window(db, task, product_id, window_days=30)
    from app.services.product_pipeline import PipelineError
    with pytest.raises(PipelineError):
        close_validation_window(db, task, product_id, [], "no evidence")


def test_m82_content_prep_uses_internal_tools(db):
    """Stage 5: content preparation restricted to internal/synthetic tools
    (external tools rejected when app_staging is true)."""
    registry = ToolRegistry()
    registry.register(ToolSpec(
        tool_id="safe_write",
        description="internal synthetic write",
        allowed_roles={"owner"},
        handler=lambda **kw: {"written": True},
        effect_scope="internal",
    ))
    registry.register(ToolSpec(
        tool_id="blocked_publish",
        description="publish",
        allowed_roles={"owner"},
        handler=lambda **kw: {"published": True},
        requires_approval=True,
        effect_scope="external",
    ))

    import app.execution_boundary as eb
    eb.get_settings = lambda: type("S", (), {"app_staging": True})()

    boundary = ExecutionBoundary(db, registry, allow_dev=False)

    # internal tool executes in staging
    r = boundary.execute(ExecutionRequest(
        actor="owner", role="owner", tool_id="safe_write", params={"content": "synthetic"},
    ))
    assert r.status == "executed", f"safe_write failed: {r.reason}"

    # external tool blocked by staging gate even with approval
    r2 = boundary.execute(ExecutionRequest(
        actor="owner", role="owner", tool_id="blocked_publish", params={"url": "http://x"},
    ))
    assert r2.status == "rejected"
    assert "staging gate" in r2.reason


def test_m82_reviewer_hold_and_resolve_flow(db):
    """Stages 6-7: Q&R and Compliance reviews apply holds; owner resolves."""
    task = _make_task(db)
    task = start_product_research(db, task, _synthetic_product_data())

    boundary = ExecutionBoundary(db, ToolRegistry(), allow_dev=False)

    esc = boundary.apply_reviewer_hold(task.id, "quality_risk", "content needs fact-checking", {})
    assert esc.status == "PENDING"

    db.refresh(task)
    from app.models.task import TaskStatus as TS
    assert task.status == TS.BLOCKED

    boundary.resolve_hold(task.id, esc.id, resolved_by="owner")
    db.refresh(task)
    assert task.status.value == "NEW"


def test_m82_owner_approval_queue_flow(db):
    """Stage 8: approval decision recorded in the queue."""
    task = _make_task(db)
    engine = ApprovalEngine(db)
    res = engine.create_approval(
        task.id, ApprovalTierEnum.TIER_4, "run blocked_publish",
        metadata={"action_hash": compute_action_hash("blocked_publish", {})},
    )
    approval = db.get(Approval, res.approval_id)
    approval.decision = ApprovalDecision.APPROVED
    approval.decided_at = datetime.now(timezone.utc)
    approval.owner = "owner_1"
    approval.decision_reason = "Approved for launch"
    db.commit()
    db.refresh(approval)

    assert approval.decision == ApprovalDecision.APPROVED
    assert approval.owner == "owner_1"

    audit = AuditService(db)
    actions = [e.action for e in audit.get_audit_trail(actor="system", target=f"approval:{approval.id}")]
    assert "approval_created" in actions
