from fastapi import APIRouter

from routers import auth, chats, health, moods

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(moods.router)
api_router.include_router(chats.router)
