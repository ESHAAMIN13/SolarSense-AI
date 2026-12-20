from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import JSONResponse

from app.api.dependencies.auth import get_refresh_repo, get_user_repo
from app.config.settings import get_settings
from app.core.authentication.security import create_access_token
from app.database.repositories.refresh_tokens import RefreshTokenRepository
from app.database.repositories.users import UserRepository
from app.modules.auth import service as refresh_service
from app.modules.users import service
from app.modules.users.schemas import LoginRequest, TokenResponse, UserCreate, UserPublic, to_public

router = APIRouter(prefix="/auth", tags=["auth"])

COOKIE_PATH = "/api/v1/auth"          # the browser sends the refresh cookie only to these endpoints


def _set_refresh_cookie(response: Response, raw: str) -> None:
    s = get_settings()
    response.set_cookie(s.refresh_cookie_name, raw, max_age=s.jwt_refresh_expire_days * 24 * 3600, httponly=True,
                        secure=s.cookie_secure, samesite="strict", path=COOKIE_PATH)


def _clear_refresh_cookie(response: Response) -> None:
    s = get_settings()
    response.delete_cookie(s.refresh_cookie_name, path=COOKIE_PATH, httponly=True, secure=s.cookie_secure,
                           samesite="strict")


def _unauthorized() -> JSONResponse:
    """401 that also removes the browser's refresh cookie (an HTTPException would drop the cookie header)."""
    resp = JSONResponse(status_code=401, content={"detail": "Not authenticated"})
    _clear_refresh_cookie(resp)
    return resp


@router.post("/register", response_model=UserPublic, status_code=201)
async def register(data: UserCreate, repo: UserRepository = Depends(get_user_repo)):
    try:
        user = await service.register_user(repo, data)
    except service.EmailAlreadyRegistered:
        raise HTTPException(status_code=409, detail="Email already registered")
    return to_public(user)


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, response: Response, repo: UserRepository = Depends(get_user_repo),
                tokens: RefreshTokenRepository = Depends(get_refresh_repo)):
    user = await service.authenticate(repo, data.email, data.password)
    if user is None:
        # same message for unknown email and wrong password
        raise HTTPException(status_code=401, detail="Invalid email or password")
    raw, _ = await refresh_service.issue(tokens, user["_id"])
    _set_refresh_cookie(response, raw)
    return TokenResponse(access_token=create_access_token(str(user["_id"])))


@router.post("/refresh", response_model=TokenResponse)
async def refresh(request: Request, response: Response, repo: UserRepository = Depends(get_user_repo),
                  tokens: RefreshTokenRepository = Depends(get_refresh_repo)):
    raw = request.cookies.get(get_settings().refresh_cookie_name)
    result = await refresh_service.rotate(tokens, raw) if raw else None
    if result is None:
        return _unauthorized()
    user_id, new_raw, _ = result
    user = await repo.get_by_id(str(user_id))
    if user is None or not user.get("is_active", True):
        await refresh_service.revoke(tokens, new_raw)
        return _unauthorized()
    _set_refresh_cookie(response, new_raw)
    return TokenResponse(access_token=create_access_token(str(user_id)))


@router.post("/logout", status_code=204)
async def logout(request: Request, tokens: RefreshTokenRepository = Depends(get_refresh_repo)):
    raw = request.cookies.get(get_settings().refresh_cookie_name)
    if raw:
        await refresh_service.revoke(tokens, raw)
    resp = Response(status_code=204)
    _clear_refresh_cookie(resp)
    return resp
