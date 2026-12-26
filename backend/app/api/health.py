from fastapi import APIRouter, Depends
from app.core.config import Settings, get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check(settings: Settings = Depends(get_settings)) -> dict:
    """Basic service health & honest integration readiness status."""
    db_type = "postgresql" if settings.database_url.startswith("postgresql") else "sqlite_local_dev"
    return {
        "status": "ok",
        "app_name": settings.app_name,
        "tagline": settings.app_tagline,
        "environment": settings.app_env,
        "database_backend": db_type,
        "integrations": settings.integration_status,
    }
