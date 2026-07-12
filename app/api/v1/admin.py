"""Admin API router."""

from fastapi import APIRouter, Depends

from app.core.pagination import PaginatedResponse, PaginationParams
from app.dependencies.auth import get_admin_service
from app.dependencies.current_user import require_superuser
from app.models.user import User
from app.schemas.admin import AuditLogResponse, LoginHistoryResponse
from app.schemas.room import RoomResponse
from app.schemas.user import UserResponse
from app.services.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/users", response_model=PaginatedResponse[UserResponse])
def admin_list_users(
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(require_superuser),
    service: AdminService = Depends(get_admin_service),
) -> PaginatedResponse[UserResponse]:
    users, total = service.list_users(pagination)
    return PaginatedResponse.create(users, total, pagination)


@router.get("/rooms", response_model=PaginatedResponse[RoomResponse])
def admin_list_rooms(
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(require_superuser),
    service: AdminService = Depends(get_admin_service),
) -> PaginatedResponse[RoomResponse]:
    rooms, total = service.list_rooms(current_user.id, pagination)
    return PaginatedResponse.create(rooms, total, pagination)


@router.get("/login-history", response_model=PaginatedResponse[LoginHistoryResponse])
def admin_login_history(
    pagination: PaginationParams = Depends(),
    _: User = Depends(require_superuser),
    service: AdminService = Depends(get_admin_service),
) -> PaginatedResponse[LoginHistoryResponse]:
    items, total = service.get_login_history(pagination)
    return PaginatedResponse.create(items, total, pagination)


@router.get("/audit-logs", response_model=PaginatedResponse[AuditLogResponse])
def admin_audit_logs(
    pagination: PaginationParams = Depends(),
    _: User = Depends(require_superuser),
    service: AdminService = Depends(get_admin_service),
) -> PaginatedResponse[AuditLogResponse]:
    items, total = service.get_audit_logs(pagination)
    return PaginatedResponse.create(items, total, pagination)
