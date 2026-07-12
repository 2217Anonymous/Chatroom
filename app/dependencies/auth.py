"""Service layer dependency injection.

Instead of instantiating UserService inside every route, we inject it via Depends.
This keeps routers thin and makes services easy to mock in tests.
"""

from fastapi import Depends
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.services.room_service import RoomService
from app.services.user_service import UserService


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(db)


def get_room_service(db: Session = Depends(get_db)) -> RoomService:
    return RoomService(db)
