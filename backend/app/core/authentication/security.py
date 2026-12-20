"""Password hashing (Argon2id) and JWT access tokens."""
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from app.config.settings import get_settings

_ph = PasswordHasher()                     # argon2-cffi default is Argon2id
_DUMMY_HASH = _ph.hash("dummy-password-used-to-equalise-timing")


def hash_password(password: str) -> str:
    return _ph.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _ph.verify(password_hash, password)
    except (VerifyMismatchError, InvalidHashError):
        return False


def burn_verify_time(password: str) -> None:
    """Spend the same time as a real check when the user does not exist."""
    verify_password(password, _DUMMY_HASH)


def create_access_token(user_id: str) -> str:
    s = get_settings()
    now = datetime.now(timezone.utc)
    payload = {"sub": user_id, "type": "access", "iat": now,
               "exp": now + timedelta(minutes=s.jwt_access_expire_minutes)}
    return jwt.encode(payload, s.jwt_secret_key, algorithm=s.jwt_algorithm)


def decode_access_token(token: str) -> str | None:
    """Return the user id inside a valid access token, otherwise None."""
    s = get_settings()
    try:
        data = jwt.decode(token, s.jwt_secret_key, algorithms=[s.jwt_algorithm],
                          options={"require": ["exp", "sub"]})
    except jwt.PyJWTError:
        return None
    if data.get("type") != "access":
        return None
    return data["sub"]
