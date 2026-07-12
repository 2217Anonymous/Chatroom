"""User-specific database queries.

Extends BaseRepository with domain queries: find by email, username, search.
All SQL lives here — the service layer calls these methods by name.
"""

from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session) -> None:
        super().__init__(User, db)

    def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email.lower())
        return self.db.scalar(stmt)

    def get_by_username(self, username: str) -> User | None:
        stmt = select(User).where(User.username == username.lower())
        return self.db.scalar(stmt)

    def email_exists(self, email: str, exclude_id: UUID | None = None) -> bool:
        stmt = select(User.id).where(User.email == email.lower())
        if exclude_id:
            stmt = stmt.where(User.id != exclude_id)
        return self.db.scalar(stmt) is not None

    def username_exists(self, username: str, exclude_id: UUID | None = None) -> bool:
        stmt = select(User.id).where(User.username == username.lower())
        if exclude_id:
            stmt = stmt.where(User.id != exclude_id)
        return self.db.scalar(stmt) is not None

    def search(self, query: str, offset: int = 0, limit: int = 20) -> list[User]:
        pattern = f"%{query.lower()}%"
        stmt = (
            select(User)
            .where(
                or_(
                    User.username.ilike(pattern),
                    User.email.ilike(pattern),
                    User.full_name.ilike(pattern),
                )
            )
            .offset(offset)
            .limit(limit)
            .order_by(User.username)
        )
        return list(self.db.scalars(stmt).all())

    def count_search(self, query: str) -> int:
        pattern = f"%{query.lower()}%"
        stmt = (
            select(func.count())
            .select_from(User)
            .where(
                or_(
                    User.username.ilike(pattern),
                    User.email.ilike(pattern),
                    User.full_name.ilike(pattern),
                )
            )
        )
        return self.db.scalar(stmt) or 0
