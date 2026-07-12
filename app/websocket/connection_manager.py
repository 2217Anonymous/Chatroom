"""WebSocket connection manager with Redis-backed presence."""

import json
from uuid import UUID

from fastapi import WebSocket
from loguru import logger

from app.config.redis import redis_client

ONLINE_KEY = "ws:online"
TYPING_KEY_PREFIX = "ws:typing:"
READ_KEY_PREFIX = "ws:read:"


class ConnectionManager:
    def __init__(self) -> None:
        self.active: dict[str, dict[UUID, WebSocket]] = {}

    async def connect(self, room_id: str, user_id: UUID, websocket: WebSocket) -> None:
        await websocket.accept()
        if room_id not in self.active:
            self.active[room_id] = {}
        self.active[room_id][user_id] = websocket
        redis_client.sadd(f"{ONLINE_KEY}:{room_id}", str(user_id))
        await self.broadcast(room_id, {"type": "user_online", "user_id": str(user_id)})

    def disconnect(self, room_id: str, user_id: UUID) -> None:
        if room_id in self.active:
            self.active[room_id].pop(user_id, None)
            if not self.active[room_id]:
                del self.active[room_id]
        redis_client.srem(f"{ONLINE_KEY}:{room_id}", str(user_id))

    async def broadcast(self, room_id: str, message: dict, exclude: UUID | None = None) -> None:
        if room_id not in self.active:
            return
        payload = json.dumps(message)
        for uid, ws in list(self.active[room_id].items()):
            if exclude and uid == exclude:
                continue
            try:
                await ws.send_text(payload)
            except Exception:
                logger.warning("Failed to send WS message to user {}", uid)

    async def send_personal(self, room_id: str, user_id: UUID, message: dict) -> None:
        if room_id in self.active and user_id in self.active[room_id]:
            await self.active[room_id][user_id].send_text(json.dumps(message))

    def get_online_users(self, room_id: str) -> list[str]:
        return list(redis_client.smembers(f"{ONLINE_KEY}:{room_id}"))

    def set_typing(self, room_id: str, user_id: UUID, is_typing: bool) -> None:
        key = f"{TYPING_KEY_PREFIX}{room_id}"
        if is_typing:
            redis_client.sadd(key, str(user_id))
        else:
            redis_client.srem(key, str(user_id))

    def get_typing_users(self, room_id: str) -> list[str]:
        return list(redis_client.smembers(f"{TYPING_KEY_PREFIX}{room_id}"))

    def mark_read(self, room_id: str, user_id: UUID, message_id: str) -> None:
        redis_client.hset(f"{READ_KEY_PREFIX}{room_id}", str(user_id), message_id)

    def get_read_receipts(self, room_id: str) -> dict[str, str]:
        return redis_client.hgetall(f"{READ_KEY_PREFIX}{room_id}")


manager = ConnectionManager()
