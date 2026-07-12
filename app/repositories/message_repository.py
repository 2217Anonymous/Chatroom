"""Message repository."""

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.message import Message
from app.repositories.base_repository import BaseRepository


class MessageRepository(BaseRepository[Message]):
    def __init__(self, db: Session) -> None:
        super().__init__(Message, db)

    def get_room_history(
        self,
        room_id: uuid.UUID,
        limit: int = 50,
        before_id: uuid.UUID | None = None,
    ) -> list[Message]:
        stmt = (
            select(Message)
            .options(joinedload(Message.user))
            .where(Message.room_id == room_id, Message.is_deleted.is_(False))
        )
        if before_id:
            before_msg = self.get_by_id(before_id)
            if before_msg:
                stmt = stmt.where(Message.created_at < before_msg.created_at)
        stmt = stmt.order_by(Message.created_at.desc()).limit(limit)
        messages = list(self.db.scalars(stmt).unique().all())
        return list(reversed(messages))

    def count_room_messages(self, room_id: uuid.UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(Message)
            .where(Message.room_id == room_id, Message.is_deleted.is_(False))
        )
        return self.db.scalar(stmt) or 0

    def soft_delete(self, message: Message) -> Message:
        message.is_deleted = True
        message.content = "[deleted]"
        return self.update(message)
