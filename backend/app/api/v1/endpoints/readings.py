from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Response

from app.api.dependencies.auth import get_current_user
from app.api.dependencies.db import get_db
from app.database.repositories.readings import ReadingRepository
from app.database.repositories.solar_systems import SolarSystemRepository
from app.modules.readings import service
from app.modules.readings.schemas import CalibrationResponse, ReadingIn, ReadingOut, to_public

router = APIRouter(prefix="/solar-systems/{system_id}", tags=["readings"])

NOT_FOUND = HTTPException(status_code=404, detail="Solar system not found")       # same answer for "missing" and "not yours"


def get_reading_repo(db=Depends(get_db)) -> ReadingRepository:
    return ReadingRepository(db)


async def own_system(system_id: str, user: dict = Depends(get_current_user), db=Depends(get_db)) -> dict:
    system = await SolarSystemRepository(db).get_owned(user["_id"], system_id)
    if system is None:
        raise NOT_FOUND
    return system


@router.put("/readings/{day}", response_model=ReadingOut)
async def save(day: date, data: ReadingIn, user: dict = Depends(get_current_user), system: dict = Depends(own_system),
               repo: ReadingRepository = Depends(get_reading_repo)):
    """Create or replace the real energy figure for one day (one reading per day)."""
    try:
        doc = await service.save_reading(repo, user["_id"], system, day, data)
    except service.InvalidReading as error:
        raise HTTPException(status_code=422, detail=error.message)
    return to_public(doc)


@router.get("/readings", response_model=list[ReadingOut])
async def list_readings(user: dict = Depends(get_current_user), system: dict = Depends(own_system),
                        repo: ReadingRepository = Depends(get_reading_repo)):
    return [to_public(d) for d in await repo.list_for_system(user["_id"], system["_id"])]


@router.delete("/readings/{day}", status_code=204)
async def delete(day: date, user: dict = Depends(get_current_user), system: dict = Depends(own_system),
                 repo: ReadingRepository = Depends(get_reading_repo)):
    if not await repo.delete(user["_id"], system["_id"], day.isoformat()):
        raise HTTPException(status_code=404, detail="Reading not found")
    return Response(status_code=204)


@router.get("/calibration", response_model=CalibrationResponse)
async def calibration(user: dict = Depends(get_current_user), system: dict = Depends(own_system),
                      repo: ReadingRepository = Depends(get_reading_repo)):
    """How close the physics estimate is to your real readings (sunny days only)."""
    return await service.calibration(repo, user["_id"], system)
