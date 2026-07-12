"""Generic base repository implementing common CRUD operations.

Repository Pattern:
  - Encapsulates all database queries
  - Services never touch SQLAlchemy directly
  - Easy to mock in unit tests
  - Single place to change query logic

Type parameter ModelT is bound to SQLAlchemy Base — any ORM model works.
"""

from typing import Generic, TypeVar
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config.database import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    def __init__(self, model: type[ModelT], db: Session) -> None:
        self.model = model
        self.db = db

    def get_by_id(self, record_id: UUID) -> ModelT | None:
        return self.db.get(self.model, record_id)

    def get_all(self, offset: int = 0, limit: int = 20) -> list[ModelT]:
        stmt = select(self.model).offset(offset).limit(limit).order_by(self.model.created_at.desc())  # type: ignore[attr-defined]
        return list(self.db.scalars(stmt).all())

    def count_all(self) -> int:
        stmt = select(func.count()).select_from(self.model)
        return self.db.scalar(stmt) or 0

    def create(self, obj: ModelT) -> ModelT:
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj: ModelT) -> ModelT:
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, obj: ModelT) -> None:
        self.db.delete(obj)
        self.db.commit()
