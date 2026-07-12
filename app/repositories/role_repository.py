"""Role and permission repositories."""

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.role import Permission, Role, role_permissions, user_roles
from app.repositories.base_repository import BaseRepository


class PermissionRepository(BaseRepository[Permission]):
    def __init__(self, db: Session) -> None:
        super().__init__(Permission, db)

    def get_by_name(self, name: str) -> Permission | None:
        return self.db.scalar(select(Permission).where(Permission.name == name))

    def get_by_ids(self, ids: list[uuid.UUID]) -> list[Permission]:
        stmt = select(Permission).where(Permission.id.in_(ids))
        return list(self.db.scalars(stmt).all())


class RoleRepository(BaseRepository[Role]):
    def __init__(self, db: Session) -> None:
        super().__init__(Role, db)

    def get_by_name(self, name: str) -> Role | None:
        return self.db.scalar(select(Role).where(Role.name == name))

    def get_with_permissions(self, role_id: uuid.UUID) -> Role | None:
        stmt = select(Role).options(joinedload(Role.permissions)).where(Role.id == role_id)
        return self.db.scalars(stmt).unique().first()

    def get_all_with_permissions(self, offset: int = 0, limit: int = 20) -> list[Role]:
        stmt = select(Role).options(joinedload(Role.permissions)).offset(offset).limit(limit)
        return list(self.db.scalars(stmt).unique().all())

    def assign_permissions(self, role: Role, permissions: list[Permission]) -> Role:
        role.permissions = permissions
        self.db.commit()
        self.db.refresh(role)
        return role

    def assign_role_to_user(self, user_id: uuid.UUID, role_id: uuid.UUID) -> None:
        self.db.execute(user_roles.insert().values(user_id=user_id, role_id=role_id))
        self.db.commit()

    def remove_role_from_user(self, user_id: uuid.UUID, role_id: uuid.UUID) -> None:
        self.db.execute(
            user_roles.delete().where(user_roles.c.user_id == user_id, user_roles.c.role_id == role_id)
        )
        self.db.commit()

    def user_has_role(self, user_id: uuid.UUID, role_id: uuid.UUID) -> bool:
        stmt = select(func.count()).select_from(user_roles).where(
            user_roles.c.user_id == user_id, user_roles.c.role_id == role_id
        )
        return (self.db.scalar(stmt) or 0) > 0
