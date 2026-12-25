"""M8.1 Staging Safety Verification.

Verifies that when APP_STAGING=true, all external-effect tool actions are
blocked server-side by the Execution Boundary (fail-closed), while
internal/synthetic actions continue to execute.
"""

import pytest
from datetime import datetime, timezone

from app.execution_boundary import ExecutionBoundary, ExecutionRequest, ToolRegistry, ToolSpec, compute_action_hash
from app.core.approval_engine import ApprovalEngine, ApprovalTierEnum
from app.models.approval import Approval, ApprovalDecision
from app.models.task import Task, TaskType, TaskStatus


@pytest.fixture
def registry():
    """Tool registry with two tools:
    - safe_read: effect_scope="internal" (allowed in staging)
    - blocked_publish: effect_scope="external" (blocked in staging, requires approval)
    """
    reg = ToolRegistry()
    reg.register(ToolSpec(
        tool_id="safe_read",
        description="internal synthetic read",
        allowed_roles={"orchestrator", "product_intelligence", "owner"},
        handler=lambda **kw: {"ok": True, "kw": kw},
        effect_scope="internal",
    ))
    reg.register(ToolSpec(
        tool_id="blocked_publish",
        description="publish action (owner-gated)",
        allowed_roles={"owner"},
        handler=lambda **kw: {"published": True},
        requires_approval=True,
        effect_scope="external",
    ))
    return reg


class _Settings:
    def __init__(self, app_staging: bool):
        self.app_staging = app_staging


def _staging_settings(value: bool):
    return _Settings(value)


def _make_task(db):
    task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def _approved_approval(db, task_id, tool_id, params):
    engine = ApprovalEngine(db)
    res = engine.create_approval(
        task_id, tier=ApprovalTierEnum.TIER_4,
        action_summary=f"run {tool_id}",
        metadata={"action_hash": compute_action_hash(tool_id, params)},
    )
    approval = db.get(Approval, res.approval_id)
    approval.decision = ApprovalDecision.APPROVED
    approval.decided_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(approval)
    return approval


def test_staging_blocks_external_action(db, registry, monkeypatch):
    monkeypatch.setattr("app.execution_boundary.get_settings", lambda: _staging_settings(True))

    boundary = ExecutionBoundary(db, registry, allow_dev=False)

    result = boundary.execute(ExecutionRequest(
        actor="owner", role="owner", tool_id="blocked_publish", params={"url": "http://example.com"},
    ))
    assert result.status == "rejected"
    assert "staging gate" in result.reason


def test_staging_allows_internal_action(db, registry, monkeypatch):
    monkeypatch.setattr("app.execution_boundary.get_settings", lambda: _staging_settings(True))

    boundary = ExecutionBoundary(db, registry, allow_dev=False)

    result = boundary.execute(ExecutionRequest(
        actor="owner", role="owner", tool_id="safe_read", params={"q": "synthetic"},
    ))
    assert result.status == "executed"


def test_staging_blocks_undeclared_tool_fail_closed(db, registry, monkeypatch):
    monkeypatch.setattr("app.execution_boundary.get_settings", lambda: _staging_settings(True))

    reg = ToolRegistry()
    reg.register(ToolSpec(
        tool_id="undeclared_tool",
        description="not declared internal",
        allowed_roles={"owner"},
        handler=lambda **kw: {"ok": True},
    ))
    boundary2 = ExecutionBoundary(db, reg, allow_dev=False)

    result = boundary2.execute(ExecutionRequest(
        actor="owner", role="owner", tool_id="undeclared_tool", params={},
    ))
    assert result.status == "rejected"
    assert "staging gate" in result.reason


def test_non_staging_allows_approved_external_action(db, registry, monkeypatch):
    monkeypatch.setattr("app.execution_boundary.get_settings", lambda: _staging_settings(False))

    boundary = ExecutionBoundary(db, registry, allow_dev=False)
    task = _make_task(db)
    appr = _approved_approval(db, task.id, "blocked_publish", {"url": "http://example.com"})

    result = boundary.execute(ExecutionRequest(
        actor="owner", role="owner", tool_id="blocked_publish", params={"url": "http://example.com"},
        approval_id=appr.id, task_id=task.id,
    ))
    assert result.status == "executed"


def test_non_staging_allows_approved_internal_action(db, registry, monkeypatch):
    monkeypatch.setattr("app.execution_boundary.get_settings", lambda: _staging_settings(False))

    boundary = ExecutionBoundary(db, registry, allow_dev=False)
    task = _make_task(db)
    appr = _approved_approval(db, task.id, "safe_read", {"q": "synthetic"})

    result = boundary.execute(ExecutionRequest(
        actor="owner", role="owner", tool_id="safe_read", params={"q": "synthetic"},
        approval_id=appr.id, task_id=task.id,
    ))
    assert result.status == "executed"
