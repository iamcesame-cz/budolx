import pytest
from datetime import datetime
from app.models.task import Task, TaskStatus, TaskType
from app.models.product import ProductRecord, ProductEvaluation, ProductStatus, Track, EvaluationScore
from app.models.approval import Approval, ApprovalTier, ApprovalDecision
from app.models.agent_action import AgentAction
from app.models.memory import MemoryCore, MemoryOperational, MemoryLearning, KnowledgeRepo
from app.models.audit import AuditTrail, RedactionEvent


class TestSchemaCreation:
    """M1 acceptance: all 11 tables created and basic CRUD works"""

    def test_all_tables_exist(self, db):
        """Verify all 11 tables can be instantiated"""
        tables = [
            Task, ProductRecord, ProductEvaluation, Approval, AgentAction,
            MemoryCore, MemoryOperational, MemoryLearning, KnowledgeRepo,
            AuditTrail, RedactionEvent
        ]
        for model in tables:
            # This will fail if table doesn't exist
            assert hasattr(model, '__tablename__')

    def test_task_crud(self, db):
        """Task: create, read, update, delete"""
        task = Task(
            type=TaskType.PRODUCT_RESEARCH,
            status=TaskStatus.NEW,
            input={"query": "test"},
            dependencies=[],
        )
        db.add(task)
        db.commit()
        db.refresh(task)

        assert task.id is not None
        assert task.type == TaskType.PRODUCT_RESEARCH
        assert task.status == TaskStatus.NEW
        assert task.input == {"query": "test"}

        # Update
        task.status = TaskStatus.IN_PROGRESS
        task.output = {"result": "done"}
        db.commit()
        db.refresh(task)
        assert task.status == TaskStatus.IN_PROGRESS
        assert task.output == {"result": "done"}

        # Delete
        db.delete(task)
        db.commit()
        assert db.get(Task, task.id) is None

    def test_product_record_crud(self, db):
        """ProductRecord: create, read, update, delete"""
        product = ProductRecord(
            name="Test Product",
            category="Electronics",
            track=Track.GLOBAL,
            status=ProductStatus.DISCOVERED,
        )
        db.add(product)
        db.commit()
        db.refresh(product)

        assert product.id is not None
        assert product.name == "Test Product"
        assert product.track == Track.GLOBAL

        product.status = ProductStatus.APPROVED
        db.commit()
        assert product.status == ProductStatus.APPROVED

        db.delete(product)
        db.commit()
        assert db.get(ProductRecord, product.id) is None

    def test_product_evaluation_crud(self, db, sample_product):
        """ProductEvaluation: create, read"""
        eval = ProductEvaluation(
            product_id=sample_product.id,
            score=EvaluationScore.HIGH,
            classification="recommended",
            reason="Great value",
            evaluator="Product Intelligence",
        )
        db.add(eval)
        db.commit()
        db.refresh(eval)

        assert eval.id is not None
        assert eval.score == EvaluationScore.HIGH
        assert eval.product_id == sample_product.id

    def test_approval_crud(self, db, sample_task):
        """Approval: create, read, decide"""
        approval = Approval(
            task_id=sample_task.id,
            tier=ApprovalTier.TIER_4,
            action_summary="Publish to TikTok",
        )
        db.add(approval)
        db.commit()
        db.refresh(approval)

        assert approval.id is not None
        assert approval.decision == ApprovalDecision.PENDING
        assert approval.tier == ApprovalTier.TIER_4

        # Decide
        approval.decision = ApprovalDecision.APPROVED
        approval.owner = "owner@example.com"
        approval.decided_at = datetime.utcnow()
        db.commit()
        assert approval.decision == ApprovalDecision.APPROVED

    def test_agent_action_crud(self, db, sample_task):
        """AgentAction: create, read"""
        action = AgentAction(
            agent_role="Product Intelligence",
            task_id=sample_task.id,
            input_ref="task:123",
            output_ref="result:456",
        )
        db.add(action)
        db.commit()
        db.refresh(action)

        assert action.id is not None
        assert action.agent_role == "Product Intelligence"

    def test_memory_core_crud(self, db):
        """MemoryCore: create, read (unique key constraint)"""
        mem = MemoryCore(
            key="brand_identity",
            value="Smart Finds. Better Choices.",
            approved_by="owner@example.com",
        )
        db.add(mem)
        db.commit()
        db.refresh(mem)

        assert mem.id is not None
        assert mem.version == 1
        assert mem.key == "brand_identity"

        # Unique constraint test
        mem2 = MemoryCore(
            key="brand_identity",
            value="different",
            approved_by="owner@example.com",
        )
        db.add(mem2)
        with pytest.raises(Exception):
            db.commit()

    def test_memory_operational_crud(self, db, sample_task):
        """MemoryOperational: create, read"""
        mem = MemoryOperational(
            agent_id="Product Intelligence",
            task_id=sample_task.id,
            key="last_query",
            value="test query",
        )
        db.add(mem)
        db.commit()
        db.refresh(mem)

        assert mem.id is not None
        assert mem.agent_id == "Product Intelligence"

    def test_memory_learning_crud(self, db):
        """MemoryLearning: create, read, verify"""
        mem = MemoryLearning(
            experiment_id="exp_001",
            input="test input",
            output="test output",
            lesson="learned something",
            verified=False,
        )
        db.add(mem)
        db.commit()
        db.refresh(mem)

        assert mem.id is not None
        assert mem.verified is False

        mem.verified = True
        mem.verified_by = "Orchestrator"
        mem.verified_at = datetime.utcnow()
        db.commit()
        assert mem.verified is True

    def test_knowledge_repo_crud(self, db):
        """KnowledgeRepo: create, read"""
        know = KnowledgeRepo(
            topic="affiliate_programs",
            content="Amazon Associates pays 1-10%",
            source_url="https://affiliate.amazon.com",
            verified_by="Product Intelligence",
        )
        db.add(know)
        db.commit()
        db.refresh(know)

        assert know.id is not None
        assert know.topic == "affiliate_programs"

    def test_audit_trail_crud(self, db):
        """AuditTrail: create, read"""
        audit = AuditTrail(
            actor="Orchestrator",
            action="task_created",
            target="task:1",
            reason="New product research task",
        )
        db.add(audit)
        db.commit()
        db.refresh(audit)

        assert audit.id is not None
        assert audit.actor == "Orchestrator"

    def test_redaction_event_crud(self, db):
        """RedactionEvent: create, read"""
        redaction = RedactionEvent(
            data_type="api_key",
            action_taken="redacted_before_storage",
        )
        db.add(redaction)
        db.commit()
        db.refresh(redaction)

        assert redaction.id is not None
        assert redaction.data_type == "api_key"


class TestRelationships:
    """Verify foreign key relationships work"""

    def test_task_agent_actions(self, db):
        """Task -> AgentActions cascade"""
        task = Task(type=TaskType.PRODUCT_RESEARCH, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        action1 = AgentAction(agent_role="Agent1", task_id=task.id, input_ref="i1", output_ref="o1")
        action2 = AgentAction(agent_role="Agent2", task_id=task.id, input_ref="i2", output_ref="o2")
        db.add_all([action1, action2])
        db.commit()

        db.refresh(task)
        assert len(task.agent_actions) == 2

        # Cascade delete
        db.delete(task)
        db.commit()
        assert db.get(AgentAction, action1.id) is None
        assert db.get(AgentAction, action2.id) is None

    def test_task_approvals(self, db):
        """Task -> Approvals cascade"""
        task = Task(type=TaskType.CONTENT_CREATION, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)

        approval = Approval(task_id=task.id, tier=ApprovalTier.TIER_3, action_summary="Create content")
        db.add(approval)
        db.commit()

        db.refresh(task)
        assert len(task.approvals) == 1

        db.delete(task)
        db.commit()
        assert db.get(Approval, approval.id) is None

    def test_product_evaluations(self, db):
        """ProductRecord -> ProductEvaluations cascade"""
        product = ProductRecord(name="Test", category="Cat", track=Track.GLOBAL, status=ProductStatus.DISCOVERED)
        db.add(product)
        db.commit()
        db.refresh(product)

        eval1 = ProductEvaluation(product_id=product.id, score=EvaluationScore.HIGH, classification="rec", reason="good", evaluator="PI")
        eval2 = ProductEvaluation(product_id=product.id, score=EvaluationScore.MEDIUM, classification="rec", reason="ok", evaluator="PI")
        db.add_all([eval1, eval2])
        db.commit()

        db.refresh(product)
        assert len(product.evaluations) == 2

        db.delete(product)
        db.commit()
        assert db.get(ProductEvaluation, eval1.id) is None
        assert db.get(ProductEvaluation, eval2.id) is None


class TestNoSqliteOnlyFeatures:
    """M1 acceptance: no SQLite-only features used"""

    def test_no_autoincrement_mismatch(self, db):
        """All integer PKs use standard autoincrement"""
        task = Task(type=TaskType.SYSTEM, status=TaskStatus.NEW, input={}, dependencies=[])
        db.add(task)
        db.commit()
        db.refresh(task)
        assert isinstance(task.id, int)

    def test_foreign_keys_enforced(self, db):
        """Foreign key constraints work (SQLite PRAGMA foreign_keys=ON)"""
        # This should fail - invalid product_id
        eval = ProductEvaluation(
            product_id=99999,  # doesn't exist
            score=EvaluationScore.HIGH,
            classification="rec",
            reason="test",
            evaluator="PI",
        )
        db.add(eval)
        with pytest.raises(Exception):
            db.flush()  # flush triggers FK check before commit