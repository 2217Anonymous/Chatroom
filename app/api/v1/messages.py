"""Messages API router."""

import uuid

from fastapi import APIRouter, Depends, File, Query, UploadFile, status

from app.dependencies.auth import get_message_service
from app.dependencies.current_user import get_current_active_user
from app.models.user import User
from app.schemas.message import MessageCreate, MessageResponse, MessageUpdate
from app.services.message_service import MessageService
from app.websocket.broadcast import (
    broadcast_message_deleted,
    broadcast_message_edited,
    broadcast_new_message,
)

router = APIRouter(prefix="/rooms/{room_id}/messages", tags=["Messages"])


@router.post("", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def send_message(
    room_id: uuid.UUID,
    data: MessageCreate,
    current_user: User = Depends(get_current_active_user),
    service: MessageService = Depends(get_message_service),
) -> MessageResponse:
    result = service.send_message(room_id, data, current_user)
    await broadcast_new_message(str(room_id), result)
    return result


@router.get("", response_model=list[MessageResponse])
def get_message_history(
    room_id: uuid.UUID,
    limit: int = Query(50, ge=1, le=100),
    before_id: uuid.UUID | None = None,
    current_user: User = Depends(get_current_active_user),
    service: MessageService = Depends(get_message_service),
) -> list[MessageResponse]:
    return service.get_history(room_id, current_user, limit=limit, before_id=before_id)


@router.put("/{message_id}", response_model=MessageResponse)
async def edit_message(
    room_id: uuid.UUID,
    message_id: uuid.UUID,
    data: MessageUpdate,
    current_user: User = Depends(get_current_active_user),
    service: MessageService = Depends(get_message_service),
) -> MessageResponse:
    result = service.edit_message(message_id, data, current_user)
    await broadcast_message_edited(str(room_id), result)
    return result


@router.delete("/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_message(
    room_id: uuid.UUID,
    message_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    service: MessageService = Depends(get_message_service),
) -> None:
    service.delete_message(message_id, current_user)
    await broadcast_message_deleted(str(room_id), message_id)


@router.post("/upload", response_model=MessageResponse)
async def upload_file(
    room_id: uuid.UUID,
    file: UploadFile = File(...),
    caption: str = "",
    current_user: User = Depends(get_current_active_user),
    service: MessageService = Depends(get_message_service),
) -> MessageResponse:
    content = await file.read()
    result = service.upload_file(room_id, file.filename or "file", content, current_user, caption)
    await broadcast_new_message(str(room_id), result)
    return result
