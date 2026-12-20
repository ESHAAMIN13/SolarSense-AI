from fastapi import APIRouter

from app.config.settings import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    """Simple liveness check. Does not touch the database."""
    s = get_settings()
    return {"status": "ok", "app": s.app_name, "version": s.app_version, "env": s.app_env}
