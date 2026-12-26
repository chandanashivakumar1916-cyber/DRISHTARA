"""DRISHTARA FastAPI Application Entry Point."""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api import auth, checkers, dashboard, evidence, guidance, health, incidents
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import engine
from app import models  # noqa: F401 - ensure all ORM models are registered on Base.metadata


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Ensure database schema exists for zero-setup local SQLite development.
    # For PostgreSQL production, run `alembic upgrade head` instead of auto-creating
    # tables on every serverless cold start.
    if not get_settings().is_production:
        Base.metadata.create_all(bind=engine)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=f"{settings.app_name} API",
        description="Prevent. Investigate. Respond. — AI-Assisted Digital Fraud Prevention & Response Platform",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if not settings.is_production else None,
        redoc_url=None,
    )

    # Restricted CORS with credentials support for HttpOnly cookies
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "X-CSRF-Token", "Accept"],
    )

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        if settings.is_production:
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response

    @app.exception_handler(Exception)
    async def safe_exception_handler(_request: Request, _exc: Exception):
        # Never leak stack traces or internal secrets to clients
        return JSONResponse(
            status_code=500,
            content={"detail": "An unexpected server error occurred. Please try again later."},
        )

    prefix = "/api/v1"
    app.include_router(health.router, prefix=prefix)
    app.include_router(auth.router, prefix=prefix)
    app.include_router(checkers.router, prefix=prefix)
    app.include_router(guidance.router, prefix=prefix)
    app.include_router(dashboard.router, prefix=prefix)
    app.include_router(incidents.router, prefix=prefix)
    app.include_router(evidence.router, prefix=prefix)

    @app.get("/")
    def root() -> dict:
        return {
            "app": settings.app_name,
            "tagline": settings.app_tagline,
            "status": "running",
            "api_health": "/api/v1/health",
        }

    return app


app = create_app()
