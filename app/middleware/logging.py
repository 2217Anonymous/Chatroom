"""HTTP-only logging middleware (WebSocket-safe)."""

import time
import uuid

from loguru import logger
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class LoggingMiddleware:
    """Pure ASGI middleware that only intercepts HTTP — WebSockets pass through untouched."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = str(uuid.uuid4())[:8]
        path = scope.get("path", "")
        method = scope.get("method", "")
        start = time.perf_counter()

        logger.info("→ {} {} [request_id={}]", method, path, request_id)

        async def send_with_request_id(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                headers.append((b"x-request-id", request_id.encode()))
                message = {**message, "headers": headers}
            await send(message)

        await self.app(scope, receive, send_with_request_id)

        duration_ms = (time.perf_counter() - start) * 1000
        logger.info("← {} {} duration={:.2f}ms [request_id={}]", method, path, duration_ms, request_id)
