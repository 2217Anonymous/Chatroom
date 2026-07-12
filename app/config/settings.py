from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str = "postgresql://postgres:123456@postgres:5432/chatroom"
    APP_NAME: str = "FastAPI Chatroom"
    DEBUG: bool = True


settings = Settings()
