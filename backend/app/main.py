import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.config.settings import get_settings
from app.database.client import create_client
from app.database.indexes.users import ensure_user_indexes

settings = get_settings()
log = logging.getLogger("solarsense")


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = create_client()
    app.state.mongo_client = client
    app.state.db = client[settings.mongodb_db]
    try:
        await ensure_user_indexes(app.state.db)
    except Exception:
        log.warning("Could not create database indexes at startup (is the database reachable?)")
    yield
    await client.close()


app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")
