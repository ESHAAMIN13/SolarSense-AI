from fastapi import APIRouter

from app.api.v1.endpoints import auth, health, readings, solar_systems, users

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(solar_systems.router)
api_router.include_router(readings.router)
