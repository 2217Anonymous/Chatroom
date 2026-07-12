"""Pydantic v2 schemas for the Users module.

Schema naming convention:
  - UserCreate   : request body for POST /users
  - UserUpdate   : request body for PUT (partial update via all-optional fields)
  - UserResponse : public response (never exposes hashed_password)
  - UserInDB     : internal schema including hashed_password (service layer only)
"""

import re
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.core.constants import (
    MAX_FULL_NAME_LENGTH,
    MAX_USERNAME_LENGTH,
    MIN_PASSWORD_LENGTH,
)


class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=MAX_USERNAME_LENGTH)
    full_name: str | None = Field(None, max_length=MAX_FULL_NAME_LENGTH)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        if not re.match(r"^[a-zA-Z0-9_]+$", value):
            raise ValueError("Username may only contain letters, numbers, and underscores")
        return value.lower()


class UserCreate(UserBase):
    password: str = Field(..., min_length=MIN_PASSWORD_LENGTH)

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, value: str) -> str:
        if not re.search(r"[A-Z]", value):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", value):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", value):
            raise ValueError("Password must contain at least one digit")
        return value


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    username: str | None = Field(None, min_length=3, max_length=MAX_USERNAME_LENGTH)
    full_name: str | None = Field(None, max_length=MAX_FULL_NAME_LENGTH)
    is_active: bool | None = None
    is_verified: bool | None = None

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if not re.match(r"^[a-zA-Z0-9_]+$", value):
            raise ValueError("Username may only contain letters, numbers, and underscores")
        return value.lower()


class UserProfileUpdate(BaseModel):
    """Fields a regular user may update on their own profile."""

    email: EmailStr | None = None
    username: str | None = Field(None, min_length=3, max_length=MAX_USERNAME_LENGTH)
    full_name: str | None = Field(None, max_length=MAX_FULL_NAME_LENGTH)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if not re.match(r"^[a-zA-Z0-9_]+$", value):
            raise ValueError("Username may only contain letters, numbers, and underscores")
        return value.lower()


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    username: str
    full_name: str | None
    avatar_url: str | None
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime


class UserInDB(UserResponse):
    hashed_password: str
    is_superuser: bool


class UserSearchParams(BaseModel):
    q: str = Field(..., min_length=1, max_length=100, description="Search query")
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)
