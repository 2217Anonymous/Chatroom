"""Authentication-related Pydantic schemas."""

from pydantic import BaseModel, EmailStr, Field

from app.schemas.user import UserCreate, UserResponse


class RegisterRequest(UserCreate):
    pass


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class RefreshRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8)


class MessageResponse(BaseModel):
    message: str


class SSOAuthURLResponse(BaseModel):
    authorization_url: str


class SSOCallbackRequest(BaseModel):
    code: str
    state: str | None = None
