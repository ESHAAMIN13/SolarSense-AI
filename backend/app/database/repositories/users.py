from bson import ObjectId
from bson.errors import InvalidId


class UserRepository:
    def __init__(self, db):
        self.col = db["users"]

    async def create(self, doc: dict) -> dict:
        result = await self.col.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    async def get_by_email(self, email: str) -> dict | None:
        return await self.col.find_one({"email": email})

    async def get_by_id(self, user_id: str) -> dict | None:
        try:
            oid = ObjectId(user_id)
        except (InvalidId, TypeError):
            return None
        return await self.col.find_one({"_id": oid})
