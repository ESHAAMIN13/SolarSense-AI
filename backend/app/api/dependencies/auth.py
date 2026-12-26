from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.api.dependencies.db import get_db
from app.core.authentication.security import decode_access_token
from app.database.repositories.rate_limits import RateLimitRepository
from app.database.repositories.refresh_tokens import RefreshTokenRepository
from app.database.repositories.users import UserRepository

bearer = HTTPBearer(auto_error=False)


def get_user_repo(db=Depends(get_db)) -> UserRepository:
    return UserRepository(db)


def get_refresh_repo(db=Depends(get_db)) -> RefreshTokenRepository:
    return RefreshTokenRepository(db)


def get_rate_limit_repo(db=Depends(get_db)) -> RateLimitRepository:
    return RateLimitRepository(db)


async def get_current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer),
                           repo: UserRepository = Depends(get_user_repo)) -> dict:
    unauthorized = HTTPException(status_code=401, detail="Not authenticated",
                                 headers={"WWW-Authenticate": "Bearer"})
    if creds is None:
        raise unauthorized
    user_id = decode_access_token(creds.credentials)
    if user_id is None:
        raise unauthorized
    user = await repo.get_by_id(user_id)
    if user is None or not user.get("is_active", True):
        raise unauthorized
    return user
