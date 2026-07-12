"""Message business logic."""

import uuid
from pathlib import Path

from loguru import logger
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.core.constants import ALLOWED_AVATAR_EXTENSIONS
from app.core.exceptions import ConflictException, ForbiddenException, NotFoundException, ValidationException
from app.core.pagination import PaginationParams
from app.models.message import Message
from app.models.user import User
from app.repositories.message_repository import MessageRepository
from app.repositories.room_member_repository import RoomMemberRepository
from app.repositories.room_repository import RoomRepository
from app.schemas.message import MessageCreate, MessageResponse, MessageUpdate

MAX_FILE_SIZE = 10 * 1024 * 1024
ALLOWED_FILE_EXTENSIONS = ALLOWED_AVATAR_EXTENSIONS | {".pdf", ".gif", ".txt"}


class MessageService:
    def __init__(self, db: Session) -> None:
        self.msg_repo = MessageRepository(db)
        self.room_repo = RoomRepository(db)
        self.member_repo = RoomMemberRepository(db)

    def send_message(self, room_id: uuid.UUID, data: MessageCreate, sender: User) -> MessageResponse:
        self._ensure_member(room_id, sender)
        if data.reply_to_id:
            reply = self.msg_repo.get_by_id(data.reply_to_id)
            if not reply or reply.room_id != room_id:
                raise NotFoundException("Reply target message not found in this room")

        message = Message(
            room_id=room_id,
            user_id=sender.id,
            content=data.content,
            reply_to_id=data.reply_to_id,
        )
        created = self.msg_repo.create(message)
        logger.info("Message sent id={} room={}", created.id, room_id)
        return self._to_response(created, sender.username)

    def get_history(
        self,
        room_id: uuid.UUID,
        user: User,
        limit: int = 50,
        before_id: uuid.UUID | None = None,
    ) -> list[MessageResponse]:
        self._ensure_member(room_id, user)
        messages = self.msg_repo.get_room_history(room_id, limit=limit, before_id=before_id)
        return [self._to_response(m, m.user.username) for m in messages]

    def edit_message(self, message_id: uuid.UUID, data: MessageUpdate, actor: User) -> MessageResponse:
        message = self._get_message_or_404(message_id)
        if message.user_id != actor.id and not actor.is_superuser:
            raise ForbiddenException("You can only edit your own messages")
        message.content = data.content
        message.is_edited = True
        updated = self.msg_repo.update(message)
        return self._to_response(updated, actor.username)

    def delete_message(self, message_id: uuid.UUID, actor: User) -> None:
        message = self._get_message_or_404(message_id)
        if message.user_id != actor.id and not actor.is_superuser:
            raise ForbiddenException("You can only delete your own messages")
        self.msg_repo.soft_delete(message)

    def upload_file(
        self,
        room_id: uuid.UUID,
        filename: str,
        content: bytes,
        sender: User,
        caption: str = "",
    ) -> MessageResponse:
        self._ensure_member(room_id, sender)
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_FILE_EXTENSIONS:
            raise ValidationException(f"File type '{ext}' not allowed")
        if len(content) > MAX_FILE_SIZE:
            raise ValidationException("File exceeds 10 MB limit")

        new_filename = f"{uuid.uuid4()}{ext}"
        file_path = settings.MESSAGE_FILE_DIR / new_filename
        file_path.write_bytes(content)

        message = Message(
            room_id=room_id,
            user_id=sender.id,
            content=caption or f"[file: {filename}]",
            file_url=f"{settings.MESSAGE_FILE_URL_PREFIX}/{new_filename}",
            file_name=filename,
        )
        created = self.msg_repo.create(message)
        return self._to_response(created, sender.username)

    def _get_message_or_404(self, message_id: uuid.UUID) -> Message:
        message = self.msg_repo.get_by_id(message_id)
        if not message or message.is_deleted:
            raise NotFoundException(f"Message '{message_id}' not found")
        return message

    def _ensure_member(self, room_id: uuid.UUID, user: User) -> None:
        if not self.room_repo.get_by_id(room_id):
            raise NotFoundException(f"Room '{room_id}' not found")
        if not user.is_superuser and not self.member_repo.is_member(room_id, user.id):
            raise ForbiddenException("You must be a room member to perform this action")

    @staticmethod
    def _to_response(message: Message, username: str) -> MessageResponse:
        return MessageResponse(
            id=message.id,
            room_id=message.room_id,
            user_id=message.user_id,
            username=username,
            content=message.content,
            reply_to_id=message.reply_to_id,
            file_url=message.file_url,
            file_name=message.file_name,
            is_edited=message.is_edited,
            created_at=message.created_at,
            updated_at=message.updated_at,
        )
