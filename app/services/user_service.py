"""User business logic layer.

Service responsibilities:
  - Validate business rules (unique email, password strength already in schema)
  - Orchestrate repository calls
  - Handle file uploads (avatar)
  - Raise domain exceptions (NotFound, Conflict, Forbidden)
  - Never return ORM objects to routers — map to Pydantic schemas

Request flow example (POST /users):
  Router → receives UserCreate schema
  Service → validates uniqueness, hashes password, calls repository.create()
  Repository → INSERT INTO users ...
  Database → PostgreSQL
"""

import uuid
from pathlib import Path

from loguru import logger
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.core.constants import ALLOWED_AVATAR_EXTENSIONS, MAX_AVATAR_SIZE_BYTES
from app.core.exceptions import ConflictException, ForbiddenException, NotFoundException, ValidationException
from app.core.pagination import PaginationParams
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserProfileUpdate, UserResponse, UserUpdate
from app.utils.password import hash_password


class UserService:
    def __init__(self, db: Session) -> None:
        self.repo = UserRepository(db)

    def create_user(self, data: UserCreate) -> UserResponse:
        logger.info("Creating user with username={}", data.username)

        if self.repo.email_exists(data.email):
            raise ConflictException(f"Email '{data.email}' is already registered")
        if self.repo.username_exists(data.username):
            raise ConflictException(f"Username '{data.username}' is already taken")

        user = User(
            email=data.email.lower(),
            username=data.username.lower(),
            full_name=data.full_name,
            hashed_password=hash_password(data.password),
        )
        created = self.repo.create(user)
        logger.info("User created id={}", created.id)
        return UserResponse.model_validate(created)

    def get_users(self, pagination: PaginationParams) -> tuple[list[UserResponse], int]:
        users = self.repo.get_all(offset=pagination.offset, limit=pagination.limit)
        total = self.repo.count_all()
        return [UserResponse.model_validate(u) for u in users], total

    def get_user_by_id(self, user_id: uuid.UUID) -> UserResponse:
        user = self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundException(f"User with id '{user_id}' not found")
        return UserResponse.model_validate(user)

    def update_user(self, user_id: uuid.UUID, data: UserUpdate, actor: User) -> UserResponse:
        if not actor.is_superuser and actor.id != user_id:
            raise ForbiddenException("Only superusers can update other users")

        user = self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundException(f"User with id '{user_id}' not found")

        self._apply_update_fields(user, data, is_admin=actor.is_superuser)
        updated = self.repo.update(user)
        logger.info("User updated id={} by actor={}", user_id, actor.id)
        return UserResponse.model_validate(updated)

    def delete_user(self, user_id: uuid.UUID, actor: User) -> None:
        if not actor.is_superuser:
            raise ForbiddenException("Only superusers can delete users")

        user = self.repo.get_by_id(user_id)
        if not user:
            raise NotFoundException(f"User with id '{user_id}' not found")

        if user.avatar_url:
            self._delete_avatar_file(user.avatar_url)

        self.repo.delete(user)
        logger.info("User deleted id={} by actor={}", user_id, actor.id)

    def search_users(self, query: str, pagination: PaginationParams) -> tuple[list[UserResponse], int]:
        users = self.repo.search(query, offset=pagination.offset, limit=pagination.limit)
        total = self.repo.count_search(query)
        return [UserResponse.model_validate(u) for u in users], total

    def get_me(self, current_user: User) -> UserResponse:
        return UserResponse.model_validate(current_user)

    def update_me(self, current_user: User, data: UserProfileUpdate) -> UserResponse:
        if data.email and self.repo.email_exists(data.email, exclude_id=current_user.id):
            raise ConflictException(f"Email '{data.email}' is already registered")
        if data.username and self.repo.username_exists(data.username, exclude_id=current_user.id):
            raise ConflictException(f"Username '{data.username}' is already taken")

        if data.email is not None:
            current_user.email = data.email.lower()
        if data.username is not None:
            current_user.username = data.username.lower()
        if data.full_name is not None:
            current_user.full_name = data.full_name

        updated = self.repo.update(current_user)
        logger.info("Profile updated for user id={}", current_user.id)
        return UserResponse.model_validate(updated)

    def upload_avatar(self, current_user: User, filename: str, content: bytes) -> UserResponse:
        self._validate_avatar(filename, content)

        if current_user.avatar_url:
            self._delete_avatar_file(current_user.avatar_url)

        ext = Path(filename).suffix.lower()
        new_filename = f"{current_user.id}{ext}"
        file_path = settings.AVATAR_DIR / new_filename
        file_path.write_bytes(content)

        current_user.avatar_url = f"{settings.AVATAR_URL_PREFIX}/{new_filename}"
        updated = self.repo.update(current_user)
        logger.info("Avatar uploaded for user id={}", current_user.id)
        return UserResponse.model_validate(updated)

    def delete_avatar(self, current_user: User) -> UserResponse:
        if not current_user.avatar_url:
            raise NotFoundException("No avatar to delete")

        self._delete_avatar_file(current_user.avatar_url)
        current_user.avatar_url = None
        updated = self.repo.update(current_user)
        logger.info("Avatar deleted for user id={}", current_user.id)
        return UserResponse.model_validate(updated)

    def _apply_update_fields(self, user: User, data: UserUpdate, is_admin: bool) -> None:
        if data.email and self.repo.email_exists(data.email, exclude_id=user.id):
            raise ConflictException(f"Email '{data.email}' is already registered")
        if data.username and self.repo.username_exists(data.username, exclude_id=user.id):
            raise ConflictException(f"Username '{data.username}' is already taken")

        if data.email is not None:
            user.email = data.email.lower()
        if data.username is not None:
            user.username = data.username.lower()
        if data.full_name is not None:
            user.full_name = data.full_name
        if is_admin:
            if data.is_active is not None:
                user.is_active = data.is_active
            if data.is_verified is not None:
                user.is_verified = data.is_verified

    @staticmethod
    def _validate_avatar(filename: str, content: bytes) -> None:
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_AVATAR_EXTENSIONS:
            raise ValidationException(
                f"Invalid file type '{ext}'. Allowed: {', '.join(ALLOWED_AVATAR_EXTENSIONS)}"
            )
        if len(content) > MAX_AVATAR_SIZE_BYTES:
            raise ValidationException("Avatar file exceeds maximum size of 5 MB")

    @staticmethod
    def _delete_avatar_file(avatar_url: str) -> None:
        filename = Path(avatar_url).name
        file_path = settings.AVATAR_DIR / filename
        if file_path.exists():
            file_path.unlink()
