"""Messages API router."""

import uuid

from fastapi import APIRouter, Depends, File, Query, UploadFile, status

from app.dependencies.auth import get_message_service
from app.dependencies.current_user import get_current_active_user
from app.models.user import User
from app.schemas.message import MessageCreate, MessageResponse, MessageUpdate
from app.services.message_service import MessageService

router = APIRouter(prefix="/rooms/{room_id}/messages", tags=["Messages"])


@router.post("", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
def send_message(
    room_id: uuid.UUID,
    data: MessageCreate,
    current_user: User = Depends(get_current_active_user),
    service: MessageService = Depends(get_message_service),
) -> MessageResponse:
    return service.send_message(room_id, data, current_user)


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
def edit_message(
    room_id: uuid.UUID,
    message_id: uuid.UUID,
    data: MessageUpdate,
    current_user: User = Depends(get_current_active_user),
    service: MessageService = Depends(get_message_service),
) -> MessageResponse:
    return service.edit_message(message_id, data, current_user)


@router.delete("/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_message(
    room_id: uuid.UUID,
    message_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    service: MessageService = Depends(get_message_service),
) -> None:
    service.delete_message(message_id, current_user)


@router.post("/upload", response_model=MessageResponse)
async def upload_file(
    room_id: uuid.UUID,
    file: UploadFile = File(...),
    caption: str = "",
    current_user: User = Depends(get_current_active_user),
    service: MessageService = Depends(get_message_service),
) -> MessageResponse:
    content = await file.read()
    return service.upload_file(room_id, file.filename or "file", content, current_user, caption)
