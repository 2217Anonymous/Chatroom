"""Aggregate all v1 API routers."""

from fastapi import APIRouter

from app.api.v1 import admin, auth, messages, roles, rooms, users

api_v1_router = APIRouter()
api_v1_router.include_router(auth.router)
api_v1_router.include_router(users.router)
api_v1_router.include_router(rooms.router)
api_v1_router.include_router(messages.router)
api_v1_router.include_router(roles.router)
api_v1_router.include_router(admin.router)
