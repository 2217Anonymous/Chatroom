"""FastAPI dependency injection for database sessions.

Usage in a router:
    def my_route(db: Session = Depends(get_db)):
        ...

FastAPI calls get_db(), yields the session, runs the route, then closes the session.
This is the "Depends" pattern — FastAPI manages the lifecycle automatically.
"""

from collections.abc import Generator

from sqlalchemy.orm import Session

from app.config.database import SessionLocal


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
