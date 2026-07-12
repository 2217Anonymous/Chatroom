from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Application
    APP_NAME: str = "FastAPI Chatroom"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "postgresql://postgres:123456@postgres:5432/chatroom"

    # Security / JWT
    SECRET_KEY: str = "change-me-in-production-use-openssl-rand-hex-32"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # File uploads
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    AVATAR_DIR: Path = BASE_DIR / "uploads" / "avatars"
    AVATAR_URL_PREFIX: str = "/uploads/avatars"


settings = Settings()

# Ensure upload directories exist at startup
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.AVATAR_DIR.mkdir(parents=True, exist_ok=True)
