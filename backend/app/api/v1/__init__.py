from fastapi import APIRouter
from app.api.v1.endpoints import dashboard, variety

api_router = APIRouter()

# 包含所有路由
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(variety.router, prefix="", tags=["variety"])
