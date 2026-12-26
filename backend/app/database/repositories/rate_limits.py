from datetime import datetime, timedelta


class RateLimitRepository:
    """One small document per event (a failed login, a registration try). MongoDB deletes them by itself after expires_at."""

    def __init__(self, db):
        self.col = db["rate_limit_events"]

    async def count_since(self, key: str, since: datetime) -> int:
        return await self.col.count_documents({"key": key, "at": {"$gt": since}})

    async def add(self, keys: list[str], now: datetime, keep_for: timedelta) -> None:
        for key in keys:
            await self.col.insert_one({"key": key, "at": now, "expires_at": now + keep_for})

    async def clear(self, key: str) -> None:
        await self.col.delete_many({"key": key})
