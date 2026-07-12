"""Service layer dependency injection."""

from fastapi import Depends
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.services.admin_service import AdminService
from app.services.auth_service import AuthService
from app.services.message_service import MessageService
from app.services.room_service import RoomService
from app.services.role_service import RoleService
from app.services.user_service import UserService


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(db)


def get_room_service(db: Session = Depends(get_db)) -> RoomService:
    return RoomService(db)


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db)


def get_role_service(db: Session = Depends(get_db)) -> RoleService:
    return RoleService(db)


def get_message_service(db: Session = Depends(get_db)) -> MessageService:
    return MessageService(db)


def get_admin_service(db: Session = Depends(get_db)) -> AdminService:
    return AdminService(db)
