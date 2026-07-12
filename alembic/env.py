"""Alembic migration environment.

Alembic tracks database schema changes as versioned Python scripts.
Run: alembic upgrade head   — apply all pending migrations
Run: alembic revision --autogenerate -m "message"  — generate from model changes
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.config.database import Base
from app.config.settings import settings
from app.models.auth import AuditLog, LoginHistory, PasswordResetToken, RefreshToken, SocialAccount  # noqa: F401
from app.models.message import Message  # noqa: F401
from app.models.role import Permission, Role  # noqa: F401
from app.models.room import Room, RoomMember  # noqa: F401
from app.models.user import User  # noqa: F401

config = context.config
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
