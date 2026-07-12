"""Admin repositories."""

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.auth import AuditLog, LoginHistory
from app.repositories.base_repository import BaseRepository


class AuditLogRepository(BaseRepository[AuditLog]):
    def __init__(self, db: Session) -> None:
        super().__init__(AuditLog, db)

    def get_all(self, offset: int = 0, limit: int = 20) -> list[AuditLog]:
        stmt = select(AuditLog).offset(offset).limit(limit).order_by(AuditLog.created_at.desc())
        return list(self.db.scalars(stmt).all())

    def count_all(self) -> int:
        return self.db.scalar(select(func.count()).select_from(AuditLog)) or 0


class AdminLoginHistoryRepository(BaseRepository[LoginHistory]):
    def __init__(self, db: Session) -> None:
        super().__init__(LoginHistory, db)

    def get_all(self, offset: int = 0, limit: int = 20) -> list[LoginHistory]:
        stmt = select(LoginHistory).offset(offset).limit(limit).order_by(LoginHistory.created_at.desc())
        return list(self.db.scalars(stmt).all())

    def count_all(self) -> int:
        return self.db.scalar(select(func.count()).select_from(LoginHistory)) or 0

    def get_by_user(self, user_id: uuid.UUID, offset: int = 0, limit: int = 20) -> list[LoginHistory]:
        stmt = (
            select(LoginHistory)
            .where(LoginHistory.user_id == user_id)
            .offset(offset)
            .limit(limit)
            .order_by(LoginHistory.created_at.desc())
        )
        return list(self.db.scalars(stmt).all())
