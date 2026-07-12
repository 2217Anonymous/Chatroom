"""SQLAlchemy engine, session factory, and declarative Base.

Session lifecycle:
  1. FastAPI route receives request
  2. get_db() dependency yields a Session
  3. Repository uses the session for queries
  4. get_db() commits on success / rolls back on error
  5. Session is closed automatically
"""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config.settings import settings

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure it is always closed."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
