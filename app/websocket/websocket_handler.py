"""WebSocket endpoint handler."""

import json
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from jose import JWTError, jwt

from app.config.settings import settings
from app.websocket.connection_manager import manager

router = APIRouter()


def _decode_ws_token(token: str) -> UUID | None:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return UUID(payload["sub"])
    except (JWTError, KeyError, ValueError):
        return None


@router.websocket("/ws/rooms/{room_id}")
async def room_websocket(websocket: WebSocket, room_id: str, token: str = "") -> None:
    user_id = _decode_ws_token(token)
    if not user_id:
        await websocket.close(code=4001)
        return

    await manager.connect(room_id, user_id, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            event_type = msg.get("type")

            if event_type == "typing":
                is_typing = msg.get("is_typing", False)
                manager.set_typing(room_id, user_id, is_typing)
                await manager.broadcast(
                    room_id,
                    {"type": "typing", "user_id": str(user_id), "is_typing": is_typing},
                    exclude=user_id,
                )
            elif event_type == "read":
                message_id = msg.get("message_id", "")
                manager.mark_read(room_id, user_id, message_id)
                await manager.broadcast(
                    room_id,
                    {"type": "read_receipt", "user_id": str(user_id), "message_id": message_id},
                )
            elif event_type == "ping":
                await manager.send_personal(room_id, user_id, {"type": "pong"})
            elif event_type == "notification":
                await manager.broadcast(room_id, {"type": "notification", **msg})
    except WebSocketDisconnect:
        manager.disconnect(room_id, user_id)
        await manager.broadcast(room_id, {"type": "user_offline", "user_id": str(user_id)})
