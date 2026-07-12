"""Rooms API router — thin layer delegating to RoomService."""

import uuid

from fastapi import APIRouter, Depends, Query, status

from app.core.pagination import PaginatedResponse, PaginationParams
from app.dependencies.auth import get_room_service
from app.dependencies.current_user import get_current_active_user
from app.models.user import User
from app.schemas.room import RoomCreate, RoomMemberResponse, RoomResponse, RoomUpdate
from app.services.room_service import RoomService

router = APIRouter(prefix="/rooms", tags=["Rooms"])


@router.post(
    "",
    response_model=RoomResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new chat room",
)
def create_room(
    data: RoomCreate,
    current_user: User = Depends(get_current_active_user),
    service: RoomService = Depends(get_room_service),
) -> RoomResponse:
    return service.create_room(data, current_user)


@router.get(
    "",
    response_model=PaginatedResponse[RoomResponse],
    summary="List visible rooms (public + your private rooms)",
)
def list_rooms(
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_active_user),
    service: RoomService = Depends(get_room_service),
) -> PaginatedResponse[RoomResponse]:
    rooms, total = service.get_rooms(current_user, pagination)
    return PaginatedResponse.create(rooms, total, pagination)


@router.get(
    "/search",
    response_model=PaginatedResponse[RoomResponse],
    summary="Search rooms by name or description",
)
def search_rooms(
    q: str = Query(..., min_length=1, max_length=100, description="Search query"),
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_active_user),
    service: RoomService = Depends(get_room_service),
) -> PaginatedResponse[RoomResponse]:
    rooms, total = service.search_rooms(current_user, q, pagination)
    return PaginatedResponse.create(rooms, total, pagination)


@router.get(
    "/me",
    response_model=PaginatedResponse[RoomResponse],
    summary="List rooms the current user has joined",
)
def list_my_rooms(
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_active_user),
    service: RoomService = Depends(get_room_service),
) -> PaginatedResponse[RoomResponse]:
    rooms, total = service.get_my_rooms(current_user, pagination)
    return PaginatedResponse.create(rooms, total, pagination)


@router.get(
    "/{room_id}",
    response_model=RoomResponse,
    summary="Get room by ID",
)
def get_room(
    room_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    service: RoomService = Depends(get_room_service),
) -> RoomResponse:
    return service.get_room_by_id(room_id, current_user)


@router.put(
    "/{room_id}",
    response_model=RoomResponse,
    summary="Update room (owner/admin or superuser)",
)
def update_room(
    room_id: uuid.UUID,
    data: RoomUpdate,
    current_user: User = Depends(get_current_active_user),
    service: RoomService = Depends(get_room_service),
) -> RoomResponse:
    return service.update_room(room_id, data, current_user)


@router.delete(
    "/{room_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete room (owner or superuser)",
)
def delete_room(
    room_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    service: RoomService = Depends(get_room_service),
) -> None:
    service.delete_room(room_id, current_user)


@router.post(
    "/{room_id}/join",
    response_model=RoomResponse,
    summary="Join a public room",
)
def join_room(
    room_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    service: RoomService = Depends(get_room_service),
) -> RoomResponse:
    return service.join_room(room_id, current_user)


@router.post(
    "/{room_id}/leave",
    response_model=RoomResponse,
    summary="Leave a room",
)
def leave_room(
    room_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    service: RoomService = Depends(get_room_service),
) -> RoomResponse:
    return service.leave_room(room_id, current_user)


@router.get(
    "/{room_id}/members",
    response_model=PaginatedResponse[RoomMemberResponse],
    summary="List room members (members only)",
)
def list_room_members(
    room_id: uuid.UUID,
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_active_user),
    service: RoomService = Depends(get_room_service),
) -> PaginatedResponse[RoomMemberResponse]:
    members, total = service.get_room_members(room_id, current_user, pagination)
    return PaginatedResponse.create(members, total, pagination)
