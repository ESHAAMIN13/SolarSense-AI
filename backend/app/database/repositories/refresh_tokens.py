from datetime import datetime


class RefreshTokenRepository:
    """Only the SHA-256 hash of a refresh token is stored, never the token itself."""

    def __init__(self, db):
        self.col = db["refresh_tokens"]

    async def create(self, doc: dict) -> dict:
        result = await self.col.insert_one(doc)
        doc["_id"] = result.inserted_id
        return doc

    async def get_by_hash(self, token_hash: str) -> dict | None:
        return await self.col.find_one({"token_hash": token_hash})

    async def claim_active(self, token_hash: str, now: datetime) -> dict | None:
        """Atomically mark a not-yet-used token as used. Only one caller can win."""
        return await self.col.find_one_and_update(
            {"token_hash": token_hash, "revoked_at": None}, {"$set": {"revoked_at": now}})

    async def revoke_family(self, family_id: str, now: datetime) -> None:
        await self.col.update_many({"family_id": family_id, "revoked_at": None}, {"$set": {"revoked_at": now}})
