"""Room membership database queries."""

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.room import RoomMember
from app.models.user import User
from app.repositories.base_repository import BaseRepository


class RoomMemberRepository(BaseRepository[RoomMember]):
    def __init__(self, db: Session) -> None:
        super().__init__(RoomMember, db)

    def is_member(self, room_id: UUID, user_id: UUID) -> bool:
        stmt = select(RoomMember.id).where(
            RoomMember.room_id == room_id,
            RoomMember.user_id == user_id,
        )
        return self.db.scalar(stmt) is not None

    def get_membership(self, room_id: UUID, user_id: UUID) -> RoomMember | None:
        stmt = select(RoomMember).where(
            RoomMember.room_id == room_id,
            RoomMember.user_id == user_id,
        )
        return self.db.scalar(stmt)

    def add_member(self, member: RoomMember) -> RoomMember:
        return self.create(member)

    def remove_member(self, member: RoomMember) -> None:
        self.delete(member)

    def get_members(self, room_id: UUID, offset: int = 0, limit: int = 20) -> list[RoomMember]:
        stmt = (
            select(RoomMember)
            .options(joinedload(RoomMember.user))
            .where(RoomMember.room_id == room_id)
            .offset(offset)
            .limit(limit)
            .order_by(RoomMember.joined_at)
        )
        return list(self.db.scalars(stmt).unique().all())

    def count_members(self, room_id: UUID) -> int:
        stmt = select(func.count()).select_from(RoomMember).where(RoomMember.room_id == room_id)
        return self.db.scalar(stmt) or 0

    def count_owners(self, room_id: UUID) -> int:
        stmt = (
            select(func.count())
            .select_from(RoomMember)
            .where(RoomMember.room_id == room_id, RoomMember.role == "owner")
        )
        return self.db.scalar(stmt) or 0
