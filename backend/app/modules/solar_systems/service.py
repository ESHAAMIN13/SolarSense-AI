from datetime import datetime, timezone

from bson import ObjectId

from app.database.repositories.readings import ReadingRepository
from app.database.repositories.solar_systems import SolarSystemRepository
from app.modules.solar_systems.schemas import SolarSystemCreate, SolarSystemUpdate

MAX_SYSTEMS_PER_USER = 50


class TooManySystems(Exception):
    pass


async def create_system(repo: SolarSystemRepository, user_id: ObjectId, data: SolarSystemCreate) -> dict:
    if await repo.count_for_user(user_id) >= MAX_SYSTEMS_PER_USER:
        raise TooManySystems
    now = datetime.now(timezone.utc)
    doc = {**data.model_dump(), "user_id": user_id, "created_at": now, "updated_at": now}
    return await repo.create(doc)


async def list_systems(repo: SolarSystemRepository, user_id: ObjectId) -> list[dict]:
    return await repo.list_for_user(user_id)


async def get_system(repo: SolarSystemRepository, user_id: ObjectId, system_id: str) -> dict | None:
    return await repo.get_owned(user_id, system_id)


async def update_system(repo: SolarSystemRepository, user_id: ObjectId, system_id: str,
                        data: SolarSystemUpdate) -> dict | None:
    changes = data.model_dump(exclude_unset=True)
    changes["updated_at"] = datetime.now(timezone.utc)
    return await repo.update_owned(user_id, system_id, changes)


async def delete_system(repo: SolarSystemRepository, user_id: ObjectId, system_id: str) -> bool:
    system = await repo.get_owned(user_id, system_id)
    if system is None:
        return False
    deleted = await repo.delete_owned(user_id, system_id)
    if deleted:
        await ReadingRepository(repo.db).delete_all_for_system(user_id, system["_id"])     # no orphaned readings
    return deleted
