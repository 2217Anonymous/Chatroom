"""FastAPI Chat Room — application entry point."""

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_v1_router
from app.config.settings import settings
from app.exceptions.handlers import register_exception_handlers
from app.middleware.logging import LoggingMiddleware
from app.websocket.websocket_handler import router as ws_router

app = FastAPI(
    title=settings.APP_NAME,
    description="Production-ready real-time chat application",
    version="1.0.0",
    debug=settings.DEBUG,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(LoggingMiddleware)

register_exception_handlers(app)

app.include_router(api_v1_router, prefix=settings.API_V1_PREFIX)
app.include_router(ws_router)

app.mount(settings.AVATAR_URL_PREFIX, StaticFiles(directory=settings.AVATAR_DIR), name="avatars")
app.mount(settings.MESSAGE_FILE_URL_PREFIX, StaticFiles(directory=settings.MESSAGE_FILE_DIR), name="message_files")


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "healthy"}
