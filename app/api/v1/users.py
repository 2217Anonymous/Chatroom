"""Users API router — thin layer that delegates all logic to UserService.

Router responsibilities ONLY:
  - Define URL paths and HTTP methods
  - Accept/validate request data via Pydantic schemas
  - Inject dependencies (service, current user)
  - Return response models
  - NO business logic here
"""

import uuid

from fastapi import APIRouter, Depends, File, Query, UploadFile, status

from app.core.pagination import PaginatedResponse, PaginationParams
from app.dependencies.auth import get_user_service
from app.dependencies.current_user import get_current_active_user, require_superuser
from app.models.user import User
from app.schemas.user import UserCreate, UserProfileUpdate, UserResponse, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
)
def create_user(
    data: UserCreate,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    return service.create_user(data)


@router.get(
    "",
    response_model=PaginatedResponse[UserResponse],
    summary="List all users (paginated)",
)
def list_users(
    pagination: PaginationParams = Depends(),
    service: UserService = Depends(get_user_service),
) -> PaginatedResponse[UserResponse]:
    users, total = service.get_users(pagination)
    return PaginatedResponse.create(users, total, pagination)


@router.get(
    "/search",
    response_model=PaginatedResponse[UserResponse],
    summary="Search users by username, email, or full name",
)
def search_users(
    q: str = Query(..., min_length=1, max_length=100, description="Search query"),
    pagination: PaginationParams = Depends(),
    service: UserService = Depends(get_user_service),
) -> PaginatedResponse[UserResponse]:
    users, total = service.search_users(q, pagination)
    return PaginatedResponse.create(users, total, pagination)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current authenticated user's profile",
)
def get_me(
    current_user: User = Depends(get_current_active_user),
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    return service.get_me(current_user)


@router.put(
    "/me",
    response_model=UserResponse,
    summary="Update current authenticated user's profile",
)
def update_me(
    data: UserProfileUpdate,
    current_user: User = Depends(get_current_active_user),
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    return service.update_me(current_user, data)


@router.post(
    "/avatar",
    response_model=UserResponse,
    summary="Upload or replace current user's avatar",
)
async def upload_avatar(
    file: UploadFile = File(..., description="Image file (jpg, png, webp; max 5MB)"),
    current_user: User = Depends(get_current_active_user),
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    content = await file.read()
    return service.upload_avatar(current_user, file.filename or "avatar.jpg", content)


@router.delete(
    "/avatar",
    response_model=UserResponse,
    summary="Delete current user's avatar",
)
def delete_avatar(
    current_user: User = Depends(get_current_active_user),
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    return service.delete_avatar(current_user)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
)
def get_user(
    user_id: uuid.UUID,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    return service.get_user_by_id(user_id)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user by ID (superuser or self)",
)
def update_user(
    user_id: uuid.UUID,
    data: UserUpdate,
    actor: User = Depends(get_current_active_user),
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    return service.update_user(user_id, data, actor)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user by ID (superuser only)",
)
def delete_user(
    user_id: uuid.UUID,
    actor: User = Depends(require_superuser),
    service: UserService = Depends(get_user_service),
) -> None:
    service.delete_user(user_id, actor)
