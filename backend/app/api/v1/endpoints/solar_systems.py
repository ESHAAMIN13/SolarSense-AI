from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from app.api.dependencies.auth import get_current_user
from app.api.dependencies.db import get_db
from app.database.repositories.solar_systems import SolarSystemRepository
from app.modules.solar_systems import estimate_service, service
from app.modules.solar_systems.estimate_schemas import EstimateResponse
from app.modules.solar_systems.schemas import SolarSystemCreate, SolarSystemPublic, SolarSystemUpdate, to_public

router = APIRouter(prefix="/solar-systems", tags=["solar-systems"])

NOT_FOUND = HTTPException(status_code=404, detail="Solar system not found")   # same answer for "missing" and "not yours"


def get_repo(db=Depends(get_db)) -> SolarSystemRepository:
    return SolarSystemRepository(db)


@router.post("", response_model=SolarSystemPublic, status_code=201)
async def create(data: SolarSystemCreate, user: dict = Depends(get_current_user),
                 repo: SolarSystemRepository = Depends(get_repo)):
    try:
        doc = await service.create_system(repo, user["_id"], data)
    except service.TooManySystems:
        raise HTTPException(status_code=409, detail=f"Limit of {service.MAX_SYSTEMS_PER_USER} solar systems reached")
    return to_public(doc)


@router.get("", response_model=list[SolarSystemPublic])
async def list_mine(user: dict = Depends(get_current_user), repo: SolarSystemRepository = Depends(get_repo)):
    return [to_public(d) for d in await service.list_systems(repo, user["_id"])]


@router.get("/{system_id}", response_model=SolarSystemPublic)
async def get_one(system_id: str, user: dict = Depends(get_current_user),
                  repo: SolarSystemRepository = Depends(get_repo)):
    doc = await service.get_system(repo, user["_id"], system_id)
    if doc is None:
        raise NOT_FOUND
    return to_public(doc)


@router.patch("/{system_id}", response_model=SolarSystemPublic)
async def update(system_id: str, data: SolarSystemUpdate, user: dict = Depends(get_current_user),
                 repo: SolarSystemRepository = Depends(get_repo)):
    if not data.model_fields_set:
        raise HTTPException(status_code=422, detail="Send at least one field to change")
    doc = await service.update_system(repo, user["_id"], system_id, data)
    if doc is None:
        raise NOT_FOUND
    return to_public(doc)


@router.delete("/{system_id}", status_code=204)
async def delete(system_id: str, user: dict = Depends(get_current_user),
                 repo: SolarSystemRepository = Depends(get_repo)):
    if not await service.delete_system(repo, user["_id"], system_id):
        raise NOT_FOUND
    return Response(status_code=204)

@router.get("/{system_id}/estimate", response_model=EstimateResponse)
async def estimate(
    system_id: str,
    day: date = Query(alias="date"),
    cloud_cover_pct: float = Query(0, ge=0, le=100),
    temp_air_c: float = Query(25, ge=-40, le=60),
    wind_ms: float = Query(2, ge=0, le=30),
    soiling_loss_pct: float = Query(0, ge=0, le=80),
    system_losses_pct: float = Query(14, ge=0, le=60),
    user: dict = Depends(get_current_user),
    repo: SolarSystemRepository = Depends(get_repo),
):
    """Physics-based ESTIMATE of one day's output for one of your systems. Not a measured value."""
    system = await service.get_system(repo, user["_id"], system_id)
    if system is None:
        raise NOT_FOUND
    return await estimate_service.run_estimate(
        system, day, cloud_cover_pct=cloud_cover_pct, temp_air_c=temp_air_c, wind_ms=wind_ms,
        soiling_loss_pct=soiling_loss_pct, system_losses_pct=system_losses_pct)
