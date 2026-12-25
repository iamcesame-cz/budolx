from fastapi import FastAPI
from app.core.config import get_settings
from app.core.database import init_db, get_db
from app.api import tasks, products, approvals, memory, audit, security_routes
from app.core.security import init_security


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
        # Initialize security (ensure users table etc.)
        with get_db() as db:
            init_security(db)

    # API v1 routers
    app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["tasks"])
    app.include_router(products.router, prefix="/api/v1/products", tags=["products"])
    app.include_router(approvals.router, prefix="/api/v1/approvals", tags=["approvals"])
    app.include_router(memory.router, prefix="/api/v1/memory", tags=["memory"])
    app.include_router(audit.router, prefix="/api/v1/audit", tags=["audit"])
    # M6.1 Owner auth + Command Center
    # security_routes.router already has /api/v1/auth prefix.
    # router_command has /command-center prefix, so we only add /api/v1 prepend:
    app.include_router(security_routes.router)
    app.include_router(security_routes.router_command, prefix="/api/v1")

    @app.get("/health")
    async def health():
        return {"status": "ok", "version": "0.1.0"}

    return app


app = create_app()