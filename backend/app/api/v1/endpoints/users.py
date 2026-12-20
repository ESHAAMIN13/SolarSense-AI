from fastapi import APIRouter, Depends

from app.api.dependencies.auth import get_current_user
from app.modules.users.schemas import UserPublic, to_public

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserPublic)
async def me(user: dict = Depends(get_current_user)):
    return to_public(user)
