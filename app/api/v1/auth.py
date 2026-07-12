"""Authentication API router."""

import secrets

from fastapi import APIRouter, Depends, Request

from app.dependencies.auth import get_auth_service
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    SSOAuthURLResponse,
    SSOCallbackRequest,
    TokenResponse,
)
from app.services.auth_service import AuthService
from app.utils.oauth import get_github_auth_url, get_google_auth_url, get_microsoft_auth_url

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


@router.post("/register", response_model=TokenResponse, summary="Register a new user")
def register(
    data: RegisterRequest,
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    return service.register(data, ip=_client_ip(request))


@router.post("/login", response_model=TokenResponse, summary="Login with email and password")
def login(
    data: LoginRequest,
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    return service.login(
        data,
        ip=_client_ip(request),
        user_agent=request.headers.get("user-agent"),
    )


@router.post("/refresh", response_model=TokenResponse, summary="Refresh access token")
def refresh_token(
    data: RefreshRequest,
    service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    return service.refresh(data.refresh_token)


@router.post("/forgot-password", response_model=MessageResponse, summary="Request password reset")
def forgot_password(
    data: ForgotPasswordRequest,
    service: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    token = service.forgot_password(data)
    return MessageResponse(message=f"Reset token (dev only): {token}")


@router.post("/reset-password", response_model=MessageResponse, summary="Reset password with token")
def reset_password(
    data: ResetPasswordRequest,
    service: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    service.reset_password(data)
    return MessageResponse(message="Password reset successfully")


@router.get("/sso/google", response_model=SSOAuthURLResponse, summary="Get Google SSO URL")
def google_sso() -> SSOAuthURLResponse:
    state = secrets.token_urlsafe(16)
    return SSOAuthURLResponse(authorization_url=get_google_auth_url(state))


@router.get("/sso/github", response_model=SSOAuthURLResponse, summary="Get GitHub SSO URL")
def github_sso() -> SSOAuthURLResponse:
    state = secrets.token_urlsafe(16)
    return SSOAuthURLResponse(authorization_url=get_github_auth_url(state))


@router.get("/sso/microsoft", response_model=SSOAuthURLResponse, summary="Get Microsoft SSO URL")
def microsoft_sso() -> SSOAuthURLResponse:
    state = secrets.token_urlsafe(16)
    return SSOAuthURLResponse(authorization_url=get_microsoft_auth_url(state))


@router.post("/sso/{provider}/callback", response_model=TokenResponse, summary="SSO OAuth callback")
async def sso_callback(
    provider: str,
    data: SSOCallbackRequest,
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    return await service.sso_callback(provider, data.code, ip=_client_ip(request))
