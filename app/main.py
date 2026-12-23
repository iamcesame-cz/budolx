from fastapi import FastAPI
from app.core.config import get_settings
from app.core.database import init_db
from app.api import tasks, products, approvals, memory, audit


def create_app(skip_init: bool = False) -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="BUDOLX API",
        version="0.1.0",
        description="AI-powered affiliate media platform",
        debug=settings.app_debug,
    )

    if not skip_init:
        init_db()

    app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["tasks"])
    app.include_router(products.router, prefix="/api/v1/products", tags=["products"])
    app.include_router(approvals.router, prefix="/api/v1/approvals", tags=["approvals"])
    app.include_router(memory.router, prefix="/api/v1/memory", tags=["memory"])
    app.include_router(audit.router, prefix="/api/v1/audit", tags=["audit"])

    @app.get("/health")
    async def health():
        return {"status": "ok", "version": "0.1.0"}

    return app


app = create_app()