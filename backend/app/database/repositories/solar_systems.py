"""Every query here is filtered by user_id: there is no way to read or change another user's system."""
from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ReturnDocument


def _oid(value):
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        return None


class SolarSystemRepository:
    def __init__(self, db):
        self.db = db
        self.col = db["solar_systems"]

    async def count_for_user(self, user_id: ObjectId) -> int:
        return await self.col.count_documents({"user_id": user_id})

    async def create(self, doc: dict) -> dict:
        result = await self.col.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    async def list_for_user(self, user_id: ObjectId, limit: int = 100) -> list[dict]:
        cursor = self.col.find({"user_id": user_id}).sort("created_at", -1)
        return await cursor.to_list(length=limit)

    async def get_owned(self, user_id: ObjectId, system_id: str) -> dict | None:
        oid = _oid(system_id)
        if oid is None:
            return None
        return await self.col.find_one({"_id": oid, "user_id": user_id})

    async def update_owned(self, user_id: ObjectId, system_id: str, changes: dict) -> dict | None:
        oid = _oid(system_id)
        if oid is None:
            return None
        return await self.col.find_one_and_update(
            {"_id": oid, "user_id": user_id}, {"$set": changes}, return_document=ReturnDocument.AFTER)

    async def delete_owned(self, user_id: ObjectId, system_id: str) -> bool:
        oid = _oid(system_id)
        if oid is None:
            return False
        result = await self.col.delete_one({"_id": oid, "user_id": user_id})
        return result.deleted_count == 1
