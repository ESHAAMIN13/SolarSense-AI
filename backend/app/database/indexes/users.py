async def ensure_user_indexes(db) -> None:
    await db["users"].create_index("email", unique=True)
    await db["solar_systems"].create_index([("user_id", 1), ("created_at", -1)])
