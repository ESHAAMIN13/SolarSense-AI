"""Refresh tokens: opaque random strings, stored hashed, rotated on every use, reuse revokes the whole family."""
import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from bson import ObjectId

from app.config.settings import get_settings
from app.database.repositories.refresh_tokens import RefreshTokenRepository


def hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


def _aware(dt: datetime) -> datetime:
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)     # MongoDB returns naive UTC datetimes


async def issue(repo: RefreshTokenRepository, user_id: ObjectId, family_id: str | None = None) -> tuple[str, datetime]:
    raw = secrets.token_urlsafe(48)
    now = datetime.now(timezone.utc)
    expires = now + timedelta(days=get_settings().jwt_refresh_expire_days)
    await repo.create({"user_id": user_id, "token_hash": hash_token(raw), "family_id": family_id or uuid.uuid4().hex,
                       "created_at": now, "expires_at": expires, "revoked_at": None})
    return raw, expires


async def rotate(repo: RefreshTokenRepository, raw: str) -> tuple[ObjectId, str, datetime] | None:
    """Exchange a valid refresh token for a new one. Returns (user_id, new_raw_token, expires) or None."""
    now = datetime.now(timezone.utc)
    token_hash = hash_token(raw)
    claimed = await repo.claim_active(token_hash, now)
    if claimed is None:
        known = await repo.get_by_hash(token_hash)
        if known is not None:                       # a used token came back: possible theft, kill the whole chain
            await repo.revoke_family(known["family_id"], now)
        return None
    if _aware(claimed["expires_at"]) <= now:
        return None
    new_raw, expires = await issue(repo, claimed["user_id"], family_id=claimed["family_id"])
    return claimed["user_id"], new_raw, expires


async def revoke(repo: RefreshTokenRepository, raw: str) -> None:
    known = await repo.get_by_hash(hash_token(raw))
    if known is not None:
        await repo.revoke_family(known["family_id"], datetime.now(timezone.utc))
