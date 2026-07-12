"""Message Pydantic schemas."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MessageCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)
    reply_to_id: uuid.UUID | None = None


class MessageUpdate(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)


class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    room_id: uuid.UUID
    user_id: uuid.UUID
    username: str
    content: str
    reply_to_id: uuid.UUID | None
    file_url: str | None
    file_name: str | None
    is_edited: bool
    created_at: datetime
    updated_at: datetime


class MessageHistoryParams(BaseModel):
    before_id: uuid.UUID | None = None
    limit: int = Field(50, ge=1, le=100)
