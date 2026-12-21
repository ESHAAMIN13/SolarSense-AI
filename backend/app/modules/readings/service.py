import asyncio
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from bson import ObjectId

from app.database.repositories.readings import ReadingRepository
from app.modules.readings.calibration import compute_calibration
from app.modules.readings.schemas import ReadingIn

MAX_AGE_DAYS = 5 * 366


class InvalidReading(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


def check_reading(system: dict, day: date, data: ReadingIn) -> None:
    today = datetime.now(ZoneInfo(system["timezone"])).date()          # "today" where the system is
    if day > today:
        raise InvalidReading("The date is in the future")
    if (today - day).days > MAX_AGE_DAYS:
        raise InvalidReading("The date is more than 5 years ago")
    if data.actual_kwh > system["dc_capacity_kw"] * 24:
        raise InvalidReading("That is more energy than this system could make in a whole day. Check the number.")


async def save_reading(repo: ReadingRepository, user_id: ObjectId, system: dict, day: date, data: ReadingIn) -> dict:
    check_reading(system, day, data)
    return await repo.upsert(user_id, system["_id"], day.isoformat(), data.model_dump(), datetime.now(timezone.utc))


async def calibration(repo: ReadingRepository, user_id: ObjectId, system: dict) -> dict:
    readings = await repo.list_for_system(user_id, system["_id"])
    result = await asyncio.to_thread(compute_calibration, system, readings)      # CPU work off the event loop
    result["system_id"] = str(system["_id"])
    return result
