from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies.db import get_db
from app.config.settings import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    """Simple liveness check. Does not touch the database."""
    s = get_settings()
    return {"status": "ok", "app": s.app_name, "version": s.app_version, "env": s.app_env}


@router.get("/health/db")
async def health_db(db=Depends(get_db)):
    """Checks that the database answers. Never exposes connection details."""
    try:
        await db.command("ping")
    except Exception:
        raise HTTPException(status_code=503, detail="Database unavailable")
    return {"status": "ok", "database": "connected"}
