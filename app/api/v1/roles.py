"""Roles API router."""

import uuid

from fastapi import APIRouter, Depends, status

from app.core.pagination import PaginatedResponse, PaginationParams
from app.dependencies.auth import get_role_service
from app.dependencies.current_user import require_superuser
from app.models.user import User
from app.schemas.auth import MessageResponse
from app.schemas.role import (
    AssignRoleRequest,
    PermissionCreate,
    PermissionResponse,
    RoleCreate,
    RoleResponse,
    RoleUpdate,
)
from app.services.role_service import RoleService

router = APIRouter(prefix="/roles", tags=["Roles"])


@router.post("/permissions", response_model=PermissionResponse, status_code=status.HTTP_201_CREATED)
def create_permission(
    data: PermissionCreate,
    _: User = Depends(require_superuser),
    service: RoleService = Depends(get_role_service),
) -> PermissionResponse:
    return service.create_permission(data)


@router.get("/permissions", response_model=PaginatedResponse[PermissionResponse])
def list_permissions(
    pagination: PaginationParams = Depends(),
    _: User = Depends(require_superuser),
    service: RoleService = Depends(get_role_service),
) -> PaginatedResponse[PermissionResponse]:
    items, total = service.list_permissions(pagination)
    return PaginatedResponse.create(items, total, pagination)


@router.post("", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
def create_role(
    data: RoleCreate,
    _: User = Depends(require_superuser),
    service: RoleService = Depends(get_role_service),
) -> RoleResponse:
    return service.create_role(data)


@router.get("", response_model=PaginatedResponse[RoleResponse])
def list_roles(
    pagination: PaginationParams = Depends(),
    _: User = Depends(require_superuser),
    service: RoleService = Depends(get_role_service),
) -> PaginatedResponse[RoleResponse]:
    items, total = service.list_roles(pagination)
    return PaginatedResponse.create(items, total, pagination)


@router.put("/{role_id}", response_model=RoleResponse)
def update_role(
    role_id: uuid.UUID,
    data: RoleUpdate,
    _: User = Depends(require_superuser),
    service: RoleService = Depends(get_role_service),
) -> RoleResponse:
    return service.update_role(role_id, data)


@router.post("/assign", response_model=MessageResponse)
def assign_role(
    data: AssignRoleRequest,
    _: User = Depends(require_superuser),
    service: RoleService = Depends(get_role_service),
) -> MessageResponse:
    service.assign_role(data)
    return MessageResponse(message="Role assigned successfully")
