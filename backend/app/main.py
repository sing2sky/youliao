from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import api_router
from app.api import analyze_api


# 创建FastAPI应用实例
app = FastAPI(
    title="原料情报局 API",
    description="CDE药品注册数据管理系统API",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(
    api_router,
    prefix="/api/v1",
    tags=["v1"]
)

app.include_router(
    analyze_api.router,
    prefix="/api/v1",
    tags=["analyze"]
)


@app.get("/")
async def root():
    """
    根路径
    """
    return {
        "message": "原料情报局 API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """
    健康检查接口
    """
    return {
        "status": "healthy",
        "service": "原料情报局 API"
    }
