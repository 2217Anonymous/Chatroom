"""FastAPI Chat Room — application entry point."""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_v1_router
from app.config.settings import settings
from app.exceptions.handlers import register_exception_handlers
from app.middleware.logging import LoggingMiddleware

app = FastAPI(
    title=settings.APP_NAME,
    description="Production-ready real-time chat application",
    version="1.0.0",
    debug=settings.DEBUG,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Middleware (order matters: first added = outermost)
app.add_middleware(LoggingMiddleware)

# Exception handlers
register_exception_handlers(app)

# API routes
app.include_router(api_v1_router, prefix=settings.API_V1_PREFIX)

# Serve uploaded avatars as static files
app.mount(settings.AVATAR_URL_PREFIX, StaticFiles(directory=settings.AVATAR_DIR), name="avatars")


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "healthy"}
