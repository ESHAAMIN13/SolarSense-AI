from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies.auth import get_user_repo
from app.core.authentication.security import create_access_token
from app.database.repositories.users import UserRepository
from app.modules.users import service
from app.modules.users.schemas import LoginRequest, TokenResponse, UserCreate, UserPublic, to_public

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserPublic, status_code=201)
async def register(data: UserCreate, repo: UserRepository = Depends(get_user_repo)):
    try:
        user = await service.register_user(repo, data)
    except service.EmailAlreadyRegistered:
        raise HTTPException(status_code=409, detail="Email already registered")
    return to_public(user)


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, repo: UserRepository = Depends(get_user_repo)):
    user = await service.authenticate(repo, data.email, data.password)
    if user is None:
        # same message for unknown email and wrong password
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return TokenResponse(access_token=create_access_token(str(user["_id"])))
