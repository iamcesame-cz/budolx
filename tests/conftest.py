import pytest
import os
import tempfile
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from app.core.database import Base
from app.models import Task, ProductRecord, ProductEvaluation, Approval, AgentAction
from app.models import MemoryCore, MemoryOperational, MemoryLearning, KnowledgeRepo
from app.models import AuditTrail, RedactionEvent
from app.models.task import TaskStatus, TaskType
from app.models.product import ProductStatus, Track, EvaluationScore
from app.models.approval import ApprovalTier, ApprovalDecision


@pytest.fixture(scope="session")
def test_engine():
    """Shared test engine for the session - lives for entire test run.
    Uses file-based SQLite to share state across connections."""
    # Create a temporary file for the test database
    fd, path = tempfile.mkstemp(suffix='.db', prefix='budolx_test_')
    os.close(fd)

    engine = create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    # Clean up temp file
    if os.path.exists(path):
        os.unlink(path)


@pytest.fixture(scope="function")
def db(test_engine):
    """Test database session - fresh session per test, shared engine."""
    SessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()  # Clean up any pending transaction
        session.close()
    # Clear all tables after test to prevent state pollution
    with test_engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(table.delete())


@pytest.fixture(scope="function")
def test_session_factory(test_engine):
    """Session factory bound to the test database engine."""
    return sessionmaker(bind=test_engine, autoflush=False, autocommit=False)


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


@pytest.fixture
def api_client(test_session_factory):
    """TestClient using fresh sessions from the test database engine."""
    from fastapi.testclient import TestClient
    from app.main import create_app
    from app.core.database import get_db
    from app.models.base import Base

    app = create_app(skip_init=True)

    def override_get_db():
        # Create a fresh session for each request from the test engine
        session = test_session_factory()
        try:
            yield session
            session.commit()  # Commit after request completes
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)