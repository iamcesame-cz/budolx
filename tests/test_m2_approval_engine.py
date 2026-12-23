import pytest
from datetime import datetime, timedelta
from app.core.approval_engine import (
    ApprovalEngine,
    ApprovalTierEnum,
    TIER_REQUIRES_OWNER,
    TIER_DESCRIPTIONS,
    APPROVAL_EXPIRY_HOURS,
    ApprovalEngineError,
)
from app.models.approval import Approval, ApprovalDecision
from app.models.task import Task, TaskStatus, TaskType


class TestApprovalEngine:
    """M2 acceptance: ApprovalEngine 7-tier approval logic"""

    # Tier requirements
    def test_tier_requires_owner(self):
        assert TIER_REQUIRES_OWNER[ApprovalTierEnum.TIER_1] is False
        assert TIER_REQUIRES_OWNER[ApprovalTierEnum.TIER_2] is False
        assert TIER_REQUIRES_OWNER[ApprovalTierEnum.TIER_3] is False
        assert TIER_REQUIRES_OWNER[ApprovalTierEnum.TIER_4] is True
        assert TIER_REQUIRES_OWNER[ApprovalTierEnum.TIER_5] is True
        assert TIER_REQUIRES_OWNER[ApprovalTierEnum.TIER_6] is True
        assert TIER_REQUIRES_OWNER[ApprovalTierEnum.TIER_7] is True

    def test_tier_descriptions_exist(self):
        for tier in ApprovalTierEnum:
            assert tier in TIER_DESCRIPTIONS
            assert len(TIER_DESCRIPTIONS[tier]) > 0

    def test_expiry_hours_configured(self):
        # Tiers 1-3 are auto-approved, no expiry needed
        for tier in [ApprovalTierEnum.TIER_4, ApprovalTierEnum.TIER_5, ApprovalTierEnum.TIER_6, ApprovalTierEnum.TIER_7]:
            assert tier in APPROVAL_EXPIRY_HOURS
            assert APPROVAL_EXPIRY_HOURS[tier] > 0

    # Create approval - auto-approve tiers 1-3
    def test_create_approval_auto_approve_tier_1(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_1,
            action_summary="test action",
            metadata={"key": "value"},
        )
        assert result.approved is True
        assert result.decision == ApprovalDecision.AUTO_APPROVED

    def test_create_approval_auto_approve_tier_2(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_2,
            action_summary="test action",
            metadata={"key": "value"},
        )
        assert result.approved is True
        assert result.decision == ApprovalDecision.AUTO_APPROVED

    def test_create_approval_auto_approve_tier_3(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_3,
            action_summary="test action",
            metadata={"key": "value"},
        )
        assert result.approved is True
        assert result.decision == ApprovalDecision.AUTO_APPROVED

    # Create approval - pending tiers 4-7
    def test_create_approval_pending_tier_4(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_4,
            action_summary="test action",
            metadata={"key": "value"},
        )
        assert result.approved is False
        assert result.decision == ApprovalDecision.PENDING
        assert result.expires_at is not None

    def test_create_approval_pending_tier_5(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_5,
            action_summary="test action",
            metadata={"key": "value"},
        )
        assert result.approved is False
        assert result.decision == ApprovalDecision.PENDING

    def test_create_approval_pending_tier_6(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_6,
            action_summary="test action",
            metadata={"key": "value"},
        )
        assert result.approved is False
        assert result.decision == ApprovalDecision.PENDING

    def test_create_approval_pending_tier_7(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_7,
            action_summary="test action",
            metadata={"key": "value"},
        )
        assert result.approved is False
        assert result.decision == ApprovalDecision.PENDING

    # Decide approval
    def test_decide_approval_approve(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_4,
            action_summary="test action",
        )
        decided = engine.decide_approval(
            approval_id=result.approval_id,
            decision=ApprovalDecision.APPROVED,
            owner="owner",
        )
        assert decided.approved is True
        assert decided.decision == ApprovalDecision.APPROVED

    def test_decide_approval_reject(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_4,
            action_summary="test action",
        )
        decided = engine.decide_approval(
            approval_id=result.approval_id,
            decision=ApprovalDecision.REJECTED,
            owner="owner",
        )
        assert decided.approved is False
        assert decided.decision == ApprovalDecision.REJECTED

    def test_decide_approval_invalid_decision(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_4,
            action_summary="test action",
        )
        with pytest.raises(ApprovalEngineError) as exc:
            engine.decide_approval(
                approval_id=result.approval_id,
                decision="invalid",  # type: ignore
                owner="owner",
            )
        assert "Invalid decision" in str(exc.value) or "Decision must be" in str(exc.value)

    def test_decide_approval_not_found(self, db):
        engine = ApprovalEngine(db)
        with pytest.raises(ApprovalEngineError) as exc:
            engine.decide_approval(
                approval_id=99999,
                decision=ApprovalDecision.APPROVED,
                owner="owner",
            )
        assert "not found" in str(exc.value)

    def test_decide_approval_already_decided(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_4,
            action_summary="test action",
        )
        engine.decide_approval(
            approval_id=result.approval_id,
            decision=ApprovalDecision.APPROVED,
            owner="owner",
        )
        with pytest.raises(ApprovalEngineError) as exc:
            engine.decide_approval(
                approval_id=result.approval_id,
                decision=ApprovalDecision.REJECTED,
                owner="owner",
            )
        assert "already decided" in str(exc.value)

    def test_decide_approval_auto_approved_cannot_change(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_1,
            action_summary="test action",
        )
        with pytest.raises(ApprovalEngineError) as exc:
            engine.decide_approval(
                approval_id=result.approval_id,
                decision=ApprovalDecision.REJECTED,
                owner="owner",
            )
        assert "already decided" in str(exc.value)

    # Expiry
    def test_check_expired_approvals(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_4,
            action_summary="test action",
        )
        # Manually set created_at to past
        approval = db.get(Approval, result.approval_id)
        approval.created_at = datetime.utcnow() - timedelta(hours=APPROVAL_EXPIRY_HOURS[ApprovalTierEnum.TIER_4] + 1)
        db.commit()

        expired = engine.check_expired_approvals()
        assert len(expired) == 1
        assert expired[0].id == result.approval_id
        assert expired[0].decision == ApprovalDecision.REJECTED
        assert expired[0].decision_reason == "Expired"

    def test_check_expired_approvals_not_expired(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_4,
            action_summary="test action",
        )
        expired = engine.check_expired_approvals()
        assert len(expired) == 0

    def test_check_expired_approvals_already_decided_not_expired(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(
            task_id=task.id,
            tier=ApprovalTierEnum.TIER_4,
            action_summary="test action",
        )
        engine.decide_approval(
            approval_id=result.approval_id,
            decision=ApprovalDecision.APPROVED,
            owner="owner",
        )
        approval = db.get(Approval, result.approval_id)
        approval.created_at = datetime.utcnow() - timedelta(hours=APPROVAL_EXPIRY_HOURS[ApprovalTierEnum.TIER_4] + 1)
        db.commit()

        expired = engine.check_expired_approvals()
        assert len(expired) == 0

    # Pending queries
    def test_get_pending_for_task(self, db):
        task1 = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        task2 = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add_all([task1, task2])
        db.commit()
        db.refresh(task1)
        db.refresh(task2)

        engine = ApprovalEngine(db)
        result1 = engine.create_approval(task_id=task1.id, tier=ApprovalTierEnum.TIER_4, action_summary="action 1")
        result2 = engine.create_approval(task_id=task1.id, tier=ApprovalTierEnum.TIER_5, action_summary="action 2")
        engine.create_approval(task_id=task2.id, tier=ApprovalTierEnum.TIER_4, action_summary="action 3")
        engine.decide_approval(result1.approval_id, ApprovalDecision.APPROVED, "owner")

        pending = engine.get_pending_for_task(task1.id)
        assert len(pending) == 1
        assert pending[0].id == result2.approval_id

    def test_get_pending_for_owner(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        result = engine.create_approval(task_id=task.id, tier=ApprovalTierEnum.TIER_4, action_summary="action")
        pending = engine.get_pending_for_owner()
        assert len(pending) == 1
        assert pending[0].id == result.approval_id

    def test_get_pending_for_owner_excludes_auto_approved(self, db):
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        engine = ApprovalEngine(db)
        engine.create_approval(task_id=task.id, tier=ApprovalTierEnum.TIER_1, action_summary="action")
        pending = engine.get_pending_for_owner()
        assert len(pending) == 0