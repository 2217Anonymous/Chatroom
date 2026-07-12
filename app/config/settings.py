from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Application
    APP_NAME: str = "FastAPI Chatroom"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"
    FRONTEND_URL: str = "http://localhost:5173"
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    # Database
    DATABASE_URL: str = "postgresql://postgres:123456@postgres:5432/chatroom"

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # Security / JWT
    SECRET_KEY: str = "change-me-in-production-use-openssl-rand-hex-32"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_RESET_EXPIRE_MINUTES: int = 30

    # OAuth SSO (configure in .env for production)
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GITHUB_CLIENT_ID: str = ""
    GITHUB_CLIENT_SECRET: str = ""
    MICROSOFT_CLIENT_ID: str = ""
    MICROSOFT_CLIENT_SECRET: str = ""

    # File uploads
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    AVATAR_DIR: Path = BASE_DIR / "uploads" / "avatars"
    MESSAGE_FILE_DIR: Path = BASE_DIR / "uploads" / "messages"
    AVATAR_URL_PREFIX: str = "/uploads/avatars"
    MESSAGE_FILE_URL_PREFIX: str = "/uploads/messages"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()

settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.AVATAR_DIR.mkdir(parents=True, exist_ok=True)
settings.MESSAGE_FILE_DIR.mkdir(parents=True, exist_ok=True)
