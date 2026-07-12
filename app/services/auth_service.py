"""Authentication business logic."""

import re
import secrets
import uuid

from loguru import logger
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, UnauthorizedException, ValidationException
from app.models.auth import LoginHistory, PasswordResetToken, RefreshToken, SocialAccount
from app.models.user import User
from app.repositories.auth_repository import (
    LoginHistoryRepository,
    PasswordResetRepository,
    RefreshTokenRepository,
    SocialAccountRepository,
)
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
)
from app.schemas.user import UserCreate, UserResponse
from app.utils.jwt import (
    create_access_token,
    create_refresh_token_value,
    get_password_reset_expiry,
    get_refresh_expiry,
    hash_token,
)
from app.utils.oauth import fetch_github_user, fetch_google_user, fetch_microsoft_user
from app.utils.password import hash_password, verify_password


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.user_repo = UserRepository(db)
        self.refresh_repo = RefreshTokenRepository(db)
        self.reset_repo = PasswordResetRepository(db)
        self.social_repo = SocialAccountRepository(db)
        self.login_history_repo = LoginHistoryRepository(db)

    def register(self, data: RegisterRequest, ip: str | None = None) -> TokenResponse:
        if self.user_repo.email_exists(data.email):
            raise ConflictException(f"Email '{data.email}' is already registered")
        if self.user_repo.username_exists(data.username):
            raise ConflictException(f"Username '{data.username}' is already taken")

        user = User(
            email=data.email.lower(),
            username=data.username.lower(),
            full_name=data.full_name,
            hashed_password=hash_password(data.password),
        )
        created = self.user_repo.create(user)
        self._record_login(created.id, created.email, True, ip)
        logger.info("User registered id={}", created.id)
        return self._issue_tokens(created)

    def login(self, data: LoginRequest, ip: str | None = None, user_agent: str | None = None) -> TokenResponse:
        user = self.user_repo.get_by_email(data.email)
        if not user or not verify_password(data.password, user.hashed_password):
            self._record_login(user.id if user else None, data.email, False, ip, user_agent)
            raise UnauthorizedException("Invalid email or password")
        if not user.is_active:
            raise UnauthorizedException("Account is deactivated")

        self._record_login(user.id, user.email, True, ip, user_agent)
        return self._issue_tokens(user)

    def refresh(self, refresh_token: str) -> TokenResponse:
        token_hash = hash_token(refresh_token)
        stored = self.refresh_repo.get_by_hash(token_hash)
        if not stored:
            raise UnauthorizedException("Invalid refresh token")

        user = self.user_repo.get_by_id(stored.user_id)
        if not user or not user.is_active:
            raise UnauthorizedException("User not found or inactive")

        stored.is_revoked = True
        self.db.commit()
        return self._issue_tokens(user)

    def forgot_password(self, data: ForgotPasswordRequest) -> str:
        user = self.user_repo.get_by_email(data.email)
        if not user:
            return "If the email exists, a reset link has been sent"

        token_value = secrets.token_urlsafe(32)
        reset = PasswordResetToken(
            user_id=user.id,
            token_hash=hash_token(token_value),
            expires_at=get_password_reset_expiry(),
        )
        self.reset_repo.create(reset)
        logger.info("Password reset requested for user={}", user.id)
        return token_value

    def reset_password(self, data: ResetPasswordRequest) -> None:
        if not re.search(r"[A-Z]", data.new_password) or not re.search(r"\d", data.new_password):
            raise ValidationException("Password must contain uppercase letter and digit")

        token_hash = hash_token(data.token)
        reset = self.reset_repo.get_valid_by_hash(token_hash)
        if not reset:
            raise UnauthorizedException("Invalid or expired reset token")

        user = self.user_repo.get_by_id(reset.user_id)
        if not user:
            raise UnauthorizedException("User not found")

        user.hashed_password = hash_password(data.new_password)
        reset.is_used = True
        self.user_repo.update(user)
        self.refresh_repo.revoke_all_for_user(user.id)

    async def sso_callback(self, provider: str, code: str, ip: str | None = None) -> TokenResponse:
        if provider == "google":
            profile = await fetch_google_user(code)
            provider_user_id = profile["id"]
            email = profile.get("email")
            name = profile.get("name")
        elif provider == "github":
            profile = await fetch_github_user(code)
            provider_user_id = str(profile["id"])
            email = profile.get("email")
            name = profile.get("name") or profile.get("login")
        elif provider == "microsoft":
            profile = await fetch_microsoft_user(code)
            provider_user_id = profile["id"]
            email = profile.get("email")
            name = profile.get("name")
        else:
            raise ValidationException(f"Unknown provider: {provider}")

        if not email:
            raise ValidationException("SSO provider did not return an email")

        social = self.social_repo.get_by_provider(provider, provider_user_id)
        if social:
            user = self.user_repo.get_by_id(social.user_id)
            if not user:
                raise UnauthorizedException("Linked user not found")
            return self._issue_tokens(user)

        user = self.user_repo.get_by_email(email)
        if not user:
            base_username = email.split("@")[0].lower()[:40]
            username = base_username
            counter = 1
            while self.user_repo.username_exists(username):
                username = f"{base_username}{counter}"
                counter += 1
            user = User(
                email=email.lower(),
                username=username,
                full_name=name,
                hashed_password=hash_password(secrets.token_urlsafe(16)),
                is_verified=True,
            )
            user = self.user_repo.create(user)

        account = SocialAccount(
            user_id=user.id,
            provider=provider,
            provider_user_id=provider_user_id,
            email=email,
        )
        self.social_repo.create(account)
        self._record_login(user.id, user.email, True, ip)
        return self._issue_tokens(user)

    def _issue_tokens(self, user: User) -> TokenResponse:
        access = create_access_token(user.id)
        refresh_value = create_refresh_token_value()
        refresh = RefreshToken(
            user_id=user.id,
            token_hash=hash_token(refresh_value),
            expires_at=get_refresh_expiry(),
        )
        self.refresh_repo.create(refresh)
        return TokenResponse(
            access_token=access,
            refresh_token=refresh_value,
            user=UserResponse.model_validate(user),
        )

    def _record_login(
        self,
        user_id: uuid.UUID | None,
        email: str,
        success: bool,
        ip: str | None = None,
        user_agent: str | None = None,
    ) -> None:
        entry = LoginHistory(
            user_id=user_id,
            email=email.lower(),
            ip_address=ip,
            user_agent=user_agent,
            success=success,
        )
        self.login_history_repo.create(entry)
