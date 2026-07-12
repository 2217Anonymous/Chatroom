"""Room-specific database queries."""

from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.room import Room, RoomMember
from app.repositories.base_repository import BaseRepository


class RoomRepository(BaseRepository[Room]):
    def __init__(self, db: Session) -> None:
        super().__init__(Room, db)

    def name_exists(self, name: str, exclude_id: UUID | None = None) -> bool:
        stmt = select(Room.id).where(Room.name == name)
        if exclude_id:
            stmt = stmt.where(Room.id != exclude_id)
        return self.db.scalar(stmt) is not None

    def get_visible_rooms(self, user_id: UUID, offset: int = 0, limit: int = 20) -> list[Room]:
        member_room_ids = select(RoomMember.room_id).where(RoomMember.user_id == user_id)
        stmt = (
            select(Room)
            .where(or_(Room.is_private.is_(False), Room.id.in_(member_room_ids)))
            .offset(offset)
            .limit(limit)
            .order_by(Room.created_at.desc())
        )
        return list(self.db.scalars(stmt).all())

    def count_visible_rooms(self, user_id: UUID) -> int:
        member_room_ids = select(RoomMember.room_id).where(RoomMember.user_id == user_id)
        stmt = (
            select(func.count())
            .select_from(Room)
            .where(or_(Room.is_private.is_(False), Room.id.in_(member_room_ids)))
        )
        return self.db.scalar(stmt) or 0

    def get_user_rooms(self, user_id: UUID, offset: int = 0, limit: int = 20) -> list[Room]:
        stmt = (
            select(Room)
            .join(RoomMember, RoomMember.room_id == Room.id)
            .where(RoomMember.user_id == user_id)
            .offset(offset)
            .limit(limit)
            .order_by(RoomMember.joined_at.desc())
        )
        return list(self.db.scalars(stmt).all())

    def count_user_rooms(self, user_id: UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(Room)
            .join(RoomMember, RoomMember.room_id == Room.id)
            .where(RoomMember.user_id == user_id)
        )
        return self.db.scalar(stmt) or 0

    def search_visible(self, user_id: UUID, query: str, offset: int = 0, limit: int = 20) -> list[Room]:
        pattern = f"%{query.lower()}%"
        member_room_ids = select(RoomMember.room_id).where(RoomMember.user_id == user_id)
        stmt = (
            select(Room)
            .where(
                or_(Room.is_private.is_(False), Room.id.in_(member_room_ids)),
                or_(Room.name.ilike(pattern), Room.description.ilike(pattern)),
            )
            .offset(offset)
            .limit(limit)
            .order_by(Room.name)
        )
        return list(self.db.scalars(stmt).all())

    def count_search_visible(self, user_id: UUID, query: str) -> int:
        pattern = f"%{query.lower()}%"
        member_room_ids = select(RoomMember.room_id).where(RoomMember.user_id == user_id)
        stmt = (
            select(func.count())
            .select_from(Room)
            .where(
                or_(Room.is_private.is_(False), Room.id.in_(member_room_ids)),
                or_(Room.name.ilike(pattern), Room.description.ilike(pattern)),
            )
        )
        return self.db.scalar(stmt) or 0

    def get_member_count(self, room_id: UUID) -> int:
        stmt = select(func.count()).select_from(RoomMember).where(RoomMember.room_id == room_id)
        return self.db.scalar(stmt) or 0
