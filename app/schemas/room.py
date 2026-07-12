"""Pydantic v2 schemas for the Rooms module."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.constants import MAX_ROOM_DESCRIPTION_LENGTH, MAX_ROOM_NAME_LENGTH


class RoomCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=MAX_ROOM_NAME_LENGTH)
    description: str | None = Field(None, max_length=MAX_ROOM_DESCRIPTION_LENGTH)
    is_private: bool = False
    max_members: int | None = Field(None, ge=2, le=1000)


class RoomUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=MAX_ROOM_NAME_LENGTH)
    description: str | None = Field(None, max_length=MAX_ROOM_DESCRIPTION_LENGTH)
    is_private: bool | None = None
    max_members: int | None = Field(None, ge=2, le=1000)


class RoomResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str | None
    is_private: bool
    created_by: uuid.UUID
    max_members: int | None
    member_count: int = 0
    created_at: datetime
    updated_at: datetime


class RoomMemberResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    username: str
    full_name: str | None
    role: str
    joined_at: datetime
