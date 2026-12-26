async def ensure_user_indexes(db) -> None:
    await db["users"].create_index("email", unique=True)
    await db["solar_systems"].create_index([("user_id", 1), ("created_at", -1)])
    await db["refresh_tokens"].create_index("token_hash", unique=True)
    await db["refresh_tokens"].create_index("family_id")
    await db["refresh_tokens"].create_index("expires_at", expireAfterSeconds=0)     # MongoDB deletes expired tokens
    await db["readings"].create_index([("system_id", 1), ("date", 1)], unique=True)  # one reading per system per day
    await db["readings"].create_index([("user_id", 1), ("system_id", 1)])
    await db["rate_limit_events"].create_index([("key", 1), ("at", -1)])
    await db["rate_limit_events"].create_index("expires_at", expireAfterSeconds=0)   # MongoDB deletes old events
