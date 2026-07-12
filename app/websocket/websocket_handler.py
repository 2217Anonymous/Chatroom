"""WebSocket endpoint handler."""

import json
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.config.database import SessionLocal
from app.repositories.room_member_repository import RoomMemberRepository
from app.utils.jwt import decode_access_token
from app.websocket.connection_manager import manager

router = APIRouter()


def _authenticate_token(token: str) -> UUID | None:
    if not token:
        return None
    try:
        payload = decode_access_token(token)
        return UUID(payload["sub"])
    except Exception:
        return None


def _is_room_member(db: Session, room_id: str, user_id: UUID) -> bool:
    try:
        room_uuid = UUID(room_id)
    except ValueError:
        return False
    return RoomMemberRepository(db).is_member(room_uuid, user_id)


@router.websocket("/ws/rooms/{room_id}")
async def room_websocket(websocket: WebSocket, room_id: str, token: str = "") -> None:
    user_id = _authenticate_token(token)
    if not user_id:
        await websocket.close(code=4001, reason="Unauthorized")
        return

    db = SessionLocal()
    try:
        if not _is_room_member(db, room_id, user_id):
            await websocket.close(code=4003, reason="Not a room member")
            return
    finally:
        db.close()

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
        pass
    finally:
        manager.disconnect(room_id, user_id)
        online = manager.get_online_users(room_id)
        await manager.broadcast(
            room_id,
            {"type": "user_offline", "user_id": str(user_id), "online_users": online},
        )
