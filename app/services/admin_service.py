"""Admin business logic."""

import uuid

from sqlalchemy.orm import Session

from app.core.pagination import PaginationParams
from app.repositories.admin_repository import AdminLoginHistoryRepository, AuditLogRepository
from app.repositories.room_repository import RoomRepository
from app.repositories.user_repository import UserRepository
from app.schemas.admin import AuditLogResponse, LoginHistoryResponse
from app.schemas.room import RoomResponse
from app.schemas.user import UserResponse
from app.services.room_service import RoomService
from app.services.user_service import UserService


class AdminService:
    def __init__(self, db: Session) -> None:
        self.user_repo = UserRepository(db)
        self.room_repo = RoomRepository(db)
        self.audit_repo = AuditLogRepository(db)
        self.login_repo = AdminLoginHistoryRepository(db)
        self.user_service = UserService(db)
        self.room_service = RoomService(db)

    def list_users(self, pagination: PaginationParams) -> tuple[list[UserResponse], int]:
        return self.user_service.get_users(pagination)

    def list_rooms(self, user_id: uuid.UUID, pagination: PaginationParams) -> tuple[list[RoomResponse], int]:
        from app.models.user import User

        user = self.user_repo.get_by_id(user_id)
        if not user:
            return [], 0
        return self.room_service.get_rooms(user, pagination)

    def get_login_history(self, pagination: PaginationParams) -> tuple[list[LoginHistoryResponse], int]:
        entries = self.login_repo.get_all(offset=pagination.offset, limit=pagination.limit)
        total = self.login_repo.count_all()
        return [LoginHistoryResponse.model_validate(e) for e in entries], total

    def get_audit_logs(self, pagination: PaginationParams) -> tuple[list[AuditLogResponse], int]:
        logs = self.audit_repo.get_all(offset=pagination.offset, limit=pagination.limit)
        total = self.audit_repo.count_all()
        return [AuditLogResponse.model_validate(log) for log in logs], total
