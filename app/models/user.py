"""User ORM model — maps to the `users` PostgreSQL table.

SQLAlchemy concepts used:
  - Mapped[type]  : type-safe column annotation (SQLAlchemy 2.0 style)
  - mapped_column : defines column constraints, indexes, defaults
  - relationship  : (added later when we link rooms/messages)
  - UUID primary key: globally unique, safe to expose in APIs
"""

import uuid
from datetime import datetime
from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.config.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    created_rooms: Mapped[list["Room"]] = relationship(
        "Room",
        back_populates="creator",
        foreign_keys="Room.created_by",
    )
    room_memberships: Mapped[list["RoomMember"]] = relationship(
        "RoomMember",
        back_populates="user",
    )
    social_accounts: Mapped[list["SocialAccount"]] = relationship(
        "SocialAccount",
        back_populates="user",
    )
    roles: Mapped[list["Role"]] = relationship(
        "Role",
        secondary="user_roles",
        back_populates="users",
    )
    messages: Mapped[list["Message"]] = relationship(
        "Message",
        back_populates="user",
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username}>"

# from sqlalchemy import inspect
# 
# def __repr__(self) -> str:
#     fields = {
#         c.key: getattr(self, c.key)
#         for c in inspect(self).mapper.column_attrs
#     }
#     return f"<User {fields}>"
