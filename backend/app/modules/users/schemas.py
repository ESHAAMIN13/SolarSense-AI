from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
    full_name: str | None = Field(default=None, max_length=100)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)


class UserPublic(BaseModel):
    id: str
    email: EmailStr
    full_name: str | None = None
    role: str
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


def to_public(doc: dict) -> UserPublic:
    return UserPublic(id=str(doc["_id"]), email=doc["email"], full_name=doc.get("full_name"),
                      role=doc.get("role", "user"), created_at=doc["created_at"])
