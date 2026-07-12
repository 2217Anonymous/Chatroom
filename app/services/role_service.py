"""Role and permission business logic."""

import uuid

from loguru import logger
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.core.pagination import PaginationParams
from app.models.role import Permission, Role
from app.repositories.role_repository import PermissionRepository, RoleRepository
from app.schemas.role import (
    AssignRoleRequest,
    PermissionCreate,
    PermissionResponse,
    RoleCreate,
    RoleResponse,
    RoleUpdate,
)


class RoleService:
    def __init__(self, db: Session) -> None:
        self.role_repo = RoleRepository(db)
        self.perm_repo = PermissionRepository(db)

    def create_permission(self, data: PermissionCreate) -> PermissionResponse:
        if self.perm_repo.get_by_name(data.name):
            raise ConflictException(f"Permission '{data.name}' already exists")
        perm = Permission(name=data.name, description=data.description)
        created = self.perm_repo.create(perm)
        return PermissionResponse.model_validate(created)

    def list_permissions(self, pagination: PaginationParams) -> tuple[list[PermissionResponse], int]:
        perms = self.perm_repo.get_all(offset=pagination.offset, limit=pagination.limit)
        total = self.perm_repo.count_all()
        return [PermissionResponse.model_validate(p) for p in perms], total

    def create_role(self, data: RoleCreate) -> RoleResponse:
        if self.role_repo.get_by_name(data.name):
            raise ConflictException(f"Role '{data.name}' already exists")

        role = Role(name=data.name, description=data.description)
        created = self.role_repo.create(role)

        if data.permission_ids:
            perms = self.perm_repo.get_by_ids(data.permission_ids)
            created = self.role_repo.assign_permissions(created, perms)

        logger.info("Role created id={}", created.id)
        return self._to_role_response(created)

    def list_roles(self, pagination: PaginationParams) -> tuple[list[RoleResponse], int]:
        roles = self.role_repo.get_all_with_permissions(offset=pagination.offset, limit=pagination.limit)
        total = self.role_repo.count_all()
        return [self._to_role_response(r) for r in roles], total

    def update_role(self, role_id: uuid.UUID, data: RoleUpdate) -> RoleResponse:
        role = self.role_repo.get_with_permissions(role_id)
        if not role:
            raise NotFoundException(f"Role '{role_id}' not found")

        if data.name is not None:
            role.name = data.name
        if data.description is not None:
            role.description = data.description
        if data.permission_ids is not None:
            perms = self.perm_repo.get_by_ids(data.permission_ids)
            role = self.role_repo.assign_permissions(role, perms)
        else:
            role = self.role_repo.update(role)

        return self._to_role_response(role)

    def assign_role(self, data: AssignRoleRequest) -> None:
        role = self.role_repo.get_by_id(data.role_id)
        if not role:
            raise NotFoundException(f"Role '{data.role_id}' not found")
        if self.role_repo.user_has_role(data.user_id, data.role_id):
            raise ConflictException("User already has this role")
        self.role_repo.assign_role_to_user(data.user_id, data.role_id)
        logger.info("Role {} assigned to user {}", data.role_id, data.user_id)

    def _to_role_response(self, role: Role) -> RoleResponse:
        return RoleResponse(
            id=role.id,
            name=role.name,
            description=role.description,
            permissions=[PermissionResponse.model_validate(p) for p in role.permissions],
            created_at=role.created_at,
        )
