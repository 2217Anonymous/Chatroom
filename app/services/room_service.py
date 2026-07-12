"""Room business logic layer."""

import uuid

from loguru import logger
from sqlalchemy.orm import Session

from app.core.constants import ROOM_ADMIN_ROLES
from app.core.exceptions import ConflictException, ForbiddenException, NotFoundException
from app.core.pagination import PaginationParams
from app.models.room import Room, RoomMember, RoomRole
from app.models.user import User
from app.repositories.room_member_repository import RoomMemberRepository
from app.repositories.room_repository import RoomRepository
from app.schemas.room import RoomCreate, RoomMemberResponse, RoomResponse, RoomUpdate


class RoomService:
    def __init__(self, db: Session) -> None:
        self.room_repo = RoomRepository(db)
        self.member_repo = RoomMemberRepository(db)

    def _to_response(self, room: Room) -> RoomResponse:
        return RoomResponse(
            id=room.id,
            name=room.name,
            description=room.description,
            is_private=room.is_private,
            created_by=room.created_by,
            max_members=room.max_members,
            member_count=self.room_repo.get_member_count(room.id),
            created_at=room.created_at,
            updated_at=room.updated_at,
        )

    def create_room(self, data: RoomCreate, creator: User) -> RoomResponse:
        logger.info("Creating room name={} by user={}", data.name, creator.id)

        if self.room_repo.name_exists(data.name):
            raise ConflictException(f"Room name '{data.name}' is already taken")

        room = Room(
            name=data.name,
            description=data.description,
            is_private=data.is_private,
            created_by=creator.id,
            max_members=data.max_members,
        )
        created = self.room_repo.create(room)

        owner_membership = RoomMember(
            room_id=created.id,
            user_id=creator.id,
            role=RoomRole.OWNER.value,
        )
        self.member_repo.add_member(owner_membership)
        logger.info("Room created id={}", created.id)
        return self._to_response(created)

    def get_rooms(self, user: User, pagination: PaginationParams) -> tuple[list[RoomResponse], int]:
        rooms = self.room_repo.get_visible_rooms(
            user.id, offset=pagination.offset, limit=pagination.limit
        )
        total = self.room_repo.count_visible_rooms(user.id)
        return [self._to_response(r) for r in rooms], total

    def get_my_rooms(self, user: User, pagination: PaginationParams) -> tuple[list[RoomResponse], int]:
        rooms = self.room_repo.get_user_rooms(
            user.id, offset=pagination.offset, limit=pagination.limit
        )
        total = self.room_repo.count_user_rooms(user.id)
        return [self._to_response(r) for r in rooms], total

    def search_rooms(
        self, user: User, query: str, pagination: PaginationParams
    ) -> tuple[list[RoomResponse], int]:
        rooms = self.room_repo.search_visible(
            user.id, query, offset=pagination.offset, limit=pagination.limit
        )
        total = self.room_repo.count_search_visible(user.id, query)
        return [self._to_response(r) for r in rooms], total

    def get_room_by_id(self, room_id: uuid.UUID, user: User) -> RoomResponse:
        room = self._get_room_or_404(room_id)
        self._ensure_can_view(room, user)
        return self._to_response(room)

    def update_room(self, room_id: uuid.UUID, data: RoomUpdate, actor: User) -> RoomResponse:
        room = self._get_room_or_404(room_id)
        self._ensure_can_manage(room_id, actor)

        if data.name and self.room_repo.name_exists(data.name, exclude_id=room_id):
            raise ConflictException(f"Room name '{data.name}' is already taken")

        if data.name is not None:
            room.name = data.name
        if data.description is not None:
            room.description = data.description
        if data.is_private is not None:
            room.is_private = data.is_private
        if data.max_members is not None:
            current_count = self.room_repo.get_member_count(room_id)
            if data.max_members < current_count:
                raise ConflictException(
                    f"Cannot set max_members to {data.max_members}; room has {current_count} members"
                )
            room.max_members = data.max_members

        updated = self.room_repo.update(room)
        logger.info("Room updated id={} by actor={}", room_id, actor.id)
        return self._to_response(updated)

    def delete_room(self, room_id: uuid.UUID, actor: User) -> None:
        room = self._get_room_or_404(room_id)
        if not actor.is_superuser:
            membership = self.member_repo.get_membership(room_id, actor.id)
            if not membership or membership.role != RoomRole.OWNER.value:
                raise ForbiddenException("Only the room owner or superuser can delete this room")

        self.room_repo.delete(room)
        logger.info("Room deleted id={} by actor={}", room_id, actor.id)

    def join_room(self, room_id: uuid.UUID, user: User) -> RoomResponse:
        room = self._get_room_or_404(room_id)

        if room.is_private:
            raise ForbiddenException("Cannot join a private room without an invitation")

        if self.member_repo.is_member(room_id, user.id):
            raise ConflictException("You are already a member of this room")

        if room.max_members is not None:
            current_count = self.room_repo.get_member_count(room_id)
            if current_count >= room.max_members:
                raise ConflictException("Room has reached maximum member capacity")

        member = RoomMember(
            room_id=room_id,
            user_id=user.id,
            role=RoomRole.MEMBER.value,
        )
        self.member_repo.add_member(member)
        logger.info("User {} joined room {}", user.id, room_id)
        return self._to_response(room)

    def leave_room(self, room_id: uuid.UUID, user: User) -> RoomResponse:
        room = self._get_room_or_404(room_id)
        membership = self.member_repo.get_membership(room_id, user.id)

        if not membership:
            raise ConflictException("You are not a member of this room")

        if membership.role == RoomRole.OWNER.value:
            owner_count = self.member_repo.count_owners(room_id)
            if owner_count <= 1:
                raise ForbiddenException(
                    "Cannot leave as the sole owner. Delete the room or transfer ownership first."
                )

        self.member_repo.remove_member(membership)
        logger.info("User {} left room {}", user.id, room_id)
        return self._to_response(room)

    def get_room_members(
        self, room_id: uuid.UUID, actor: User, pagination: PaginationParams
    ) -> tuple[list[RoomMemberResponse], int]:
        self._get_room_or_404(room_id)
        if not actor.is_superuser and not self.member_repo.is_member(room_id, actor.id):
            raise ForbiddenException("Only room members can view the member list")

        members = self.member_repo.get_members(
            room_id, offset=pagination.offset, limit=pagination.limit
        )
        total = self.member_repo.count_members(room_id)
        return [self._member_to_response(m) for m in members], total

    def _get_room_or_404(self, room_id: uuid.UUID) -> Room:
        room = self.room_repo.get_by_id(room_id)
        if not room:
            raise NotFoundException(f"Room with id '{room_id}' not found")
        return room

    def _ensure_can_view(self, room: Room, user: User) -> None:
        if room.is_private and not self.member_repo.is_member(room.id, user.id) and not user.is_superuser:
            raise ForbiddenException("You do not have access to this private room")

    def _ensure_can_manage(self, room_id: uuid.UUID, actor: User) -> None:
        if actor.is_superuser:
            return
        membership = self.member_repo.get_membership(room_id, actor.id)
        if not membership or membership.role not in ROOM_ADMIN_ROLES:
            raise ForbiddenException("Only room owners or admins can perform this action")

    @staticmethod
    def _member_to_response(member: RoomMember) -> RoomMemberResponse:
        user: User = member.user
        return RoomMemberResponse(
            id=member.id,
            user_id=member.user_id,
            username=user.username,
            full_name=user.full_name,
            role=member.role,
            joined_at=member.joined_at,
        )
