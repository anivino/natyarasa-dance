from fastapi import FastAPI

from backend.app.domains.auth.routes import router as auth_router
from backend.app.domains.payments.routes import router as payments_router
from backend.app.domains.school_operations.routes import (
    public_router as public_school_router,
)
from backend.app.domains.school_operations.routes import router as school_router
from backend.app.domains.student_portal.routes import router as student_portal_router


def create_app() -> FastAPI:
    app = FastAPI(title="Natyarasa School Platform API")

    @app.get("/healthz", tags=["health"])
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(auth_router, prefix="/api")
    app.include_router(public_school_router, prefix="/api")
    app.include_router(student_portal_router, prefix="/api")
    app.include_router(school_router, prefix="/api")
    app.include_router(payments_router, prefix="/api")
    return app


app = create_app()
