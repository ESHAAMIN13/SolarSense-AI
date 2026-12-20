import asyncio
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from app.core.authentication.security import burn_verify_time, hash_password, verify_password
from app.database.repositories.users import UserRepository
from app.modules.users.schemas import UserCreate


class EmailAlreadyRegistered(Exception):
    pass


async def register_user(repo: UserRepository, data: UserCreate) -> dict:
    email = data.email.lower()
    if await repo.get_by_email(email):
        raise EmailAlreadyRegistered
    password_hash = await asyncio.to_thread(hash_password, data.password)   # CPU heavy: keep off the event loop
    doc = {"email": email, "password_hash": password_hash, "full_name": data.full_name,
           "role": "user", "is_active": True, "created_at": datetime.now(timezone.utc)}
    try:
        return await repo.create(doc)
    except DuplicateKeyError:
        raise EmailAlreadyRegistered


async def authenticate(repo: UserRepository, email: str, password: str) -> dict | None:
    user = await repo.get_by_email(email.lower())
    if user is None:
        await asyncio.to_thread(burn_verify_time, password)
        return None
    ok = await asyncio.to_thread(verify_password, password, user["password_hash"])
    if not ok or not user.get("is_active", True):
        return None
    return user
