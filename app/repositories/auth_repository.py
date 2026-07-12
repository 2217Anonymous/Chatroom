"""Authentication repositories."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.auth import LoginHistory, PasswordResetToken, RefreshToken, SocialAccount
from app.repositories.base_repository import BaseRepository


class RefreshTokenRepository(BaseRepository[RefreshToken]):
    def __init__(self, db: Session) -> None:
        super().__init__(RefreshToken, db)

    def get_by_hash(self, token_hash: str) -> RefreshToken | None:
        stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash, RefreshToken.is_revoked.is_(False))
        return self.db.scalar(stmt)

    def revoke_all_for_user(self, user_id: uuid.UUID) -> None:
        stmt = select(RefreshToken).where(RefreshToken.user_id == user_id, RefreshToken.is_revoked.is_(False))
        tokens = self.db.scalars(stmt).all()
        for token in tokens:
            token.is_revoked = True
        self.db.commit()


class PasswordResetRepository(BaseRepository[PasswordResetToken]):
    def __init__(self, db: Session) -> None:
        super().__init__(PasswordResetToken, db)

    def get_valid_by_hash(self, token_hash: str) -> PasswordResetToken | None:
        stmt = select(PasswordResetToken).where(
            PasswordResetToken.token_hash == token_hash,
            PasswordResetToken.is_used.is_(False),
            PasswordResetToken.expires_at > datetime.now(UTC),
        )
        return self.db.scalar(stmt)


class SocialAccountRepository(BaseRepository[SocialAccount]):
    def __init__(self, db: Session) -> None:
        super().__init__(SocialAccount, db)

    def get_by_provider(self, provider: str, provider_user_id: str) -> SocialAccount | None:
        stmt = select(SocialAccount).where(
            SocialAccount.provider == provider,
            SocialAccount.provider_user_id == provider_user_id,
        )
        return self.db.scalar(stmt)


class LoginHistoryRepository(BaseRepository[LoginHistory]):
    def __init__(self, db: Session) -> None:
        super().__init__(LoginHistory, db)

    def get_by_user(self, user_id: uuid.UUID, offset: int = 0, limit: int = 20) -> list[LoginHistory]:
        stmt = (
            select(LoginHistory)
            .where(LoginHistory.user_id == user_id)
            .offset(offset)
            .limit(limit)
            .order_by(LoginHistory.created_at.desc())
        )
        return list(self.db.scalars(stmt).all())
