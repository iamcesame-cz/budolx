import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from app.core.database import Base
from app.models import Task, ProductRecord, ProductEvaluation, Approval, AgentAction
from app.models import MemoryCore, MemoryOperational, MemoryLearning, KnowledgeRepo
from app.models import AuditTrail, RedactionEvent
from app.models.task import TaskStatus, TaskType
from app.models.product import ProductStatus, Track, EvaluationScore
from app.models.approval import ApprovalTier, ApprovalDecision


@pytest.fixture(scope="function")
def db():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    with Session(engine) as session:
        yield session
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def sample_task(db):
    task = Task(
        type=TaskType.PRODUCT_RESEARCH,
        status=TaskStatus.NEW,
        input={"query": "test product"},
        dependencies=[],
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@pytest.fixture
def sample_product(db):
    product = ProductRecord(
        name="Test Product",
        category="Electronics",
        track=Track.GLOBAL,
        status=ProductStatus.DISCOVERED,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product