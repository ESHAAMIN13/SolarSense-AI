async def ensure_user_indexes(db) -> None:
    await db["users"].create_index("email", unique=True)
