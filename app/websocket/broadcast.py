"""WebSocket broadcast helpers."""

from uuid import UUID

from app.schemas.message import MessageResponse
from app.websocket.connection_manager import manager


async def broadcast_new_message(room_id: str, message: MessageResponse) -> None:
    await manager.broadcast(
        room_id,
        {"type": "new_message", "message": message.model_dump(mode="json")},
    )


async def broadcast_message_edited(room_id: str, message: MessageResponse) -> None:
    await manager.broadcast(
        room_id,
        {"type": "message_edited", "message": message.model_dump(mode="json")},
    )


async def broadcast_message_deleted(room_id: str, message_id: UUID) -> None:
    await manager.broadcast(
        room_id,
        {"type": "message_deleted", "message_id": str(message_id)},
    )
