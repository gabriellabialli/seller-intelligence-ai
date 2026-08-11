from fastapi import APIRouter
from app.api import ai, auth, health, users
from backend.app.api import product

api_router = APIRouter()

api_router.include_router(health.router, prefix="/health", tags=["Healthcheck"])
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(product.router, prefix="/products", tags=["Products"])
api_router.include_router(ai.router, prefix="/ai", tags=["AI Copilot"])