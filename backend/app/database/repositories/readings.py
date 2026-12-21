"""Every query is filtered by user_id AND system_id."""
from datetime import datetime

from bson import ObjectId
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError


class ReadingRepository:
    def __init__(self, db):
        self.col = db["readings"]

    async def upsert(self, user_id: ObjectId, system_id: ObjectId, day: str, fields: dict, now: datetime) -> dict:
        flt = {"user_id": user_id, "system_id": system_id, "date": day}
        for _ in range(2):                                   # second round only if two requests raced to insert
            existing = await self.col.find_one(flt)
            if existing:
                return await self.col.find_one_and_update(
                    {**flt, "_id": existing["_id"]}, {"$set": {**fields, "updated_at": now}}, return_document=ReturnDocument.AFTER)
            try:
                doc = {**flt, **fields, "created_at": now, "updated_at": now}
                result = await self.col.insert_one(doc)
                doc["_id"] = result.inserted_id
                return doc
            except DuplicateKeyError:
                continue
        raise RuntimeError("could not save reading")

    async def list_for_system(self, user_id: ObjectId, system_id: ObjectId, limit: int = 400) -> list[dict]:
        cursor = self.col.find({"user_id": user_id, "system_id": system_id}).sort("date", -1)
        return await cursor.to_list(length=limit)

    async def delete(self, user_id: ObjectId, system_id: ObjectId, day: str) -> bool:
        result = await self.col.delete_one({"user_id": user_id, "system_id": system_id, "date": day})
        return result.deleted_count == 1

    async def delete_all_for_system(self, user_id: ObjectId, system_id: ObjectId) -> None:
        await self.col.delete_many({"user_id": user_id, "system_id": system_id})
