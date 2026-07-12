"""Aggregate all v1 API routers."""

from fastapi import APIRouter
from app.api.v1 import auth, rooms, users

api_v1_router = APIRouter()
api_v1_router.include_router(auth.router)
api_v1_router.include_router(users.router)
api_v1_router.include_router(rooms.router)
