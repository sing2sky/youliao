#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
原料产品信息展示FastAPI服务器
基于FastAPI框架，提供高性能RESTful API接口和前端页面服务
"""

from fastapi import FastAPI, HTTPException, Query, Path
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import json
from datetime import datetime
from api_supplier_dashboard import APISupplierDashboard
import logging
import uvicorn
import os

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="原料产品信息展示API",
    description="提供原料品种搜索、企业活跃度分析、供应链网络查询等功能",
    version="1.0.0"
)

# 配置静态文件服务
try:
    # 创建静态文件目录
    os.makedirs("static", exist_ok=True)
    os.makedirs("templates", exist_ok=True)
    
    # 挂载静态文件
    app.mount("/static", StaticFiles(directory="static"), name="static")
    
    # 初始化模板引擎
    templates = Jinja2Templates(directory="templates")
    
    logger.info("静态文件服务配置成功")
except Exception as e:
    logger.warning(f"静态文件服务配置失败: {e}")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据模型定义
class HealthResponse(BaseModel):
    status: str
    timestamp: str
    system: str

class SearchRequest(BaseModel):
    q: str
    limit: Optional[int] = 10

class SearchResponse(BaseModel):
    success: bool
    query: str
    timestamp: str
    data: Dict[str, Any]

class ErrorResponse(BaseModel):
    success: bool
    error: str
    timestamp: str

# 初始化展示系统
dashboard = None

@app.on_event("startup")
async def startup_event():
    """应用启动时初始化"""
    global dashboard
    try:
        # 使用真实的CDE数据库路径
        dashboard = APISupplierDashboard(sql_db_path="d:\\youliaotest\\data\\youliao_main.db")
        logger.info("原料产品信息展示系统初始化成功")
    except Exception as e:
        logger.error(f"初始化展示系统失败: {e}")
        raise

@app.get("/", response_class=HTMLResponse)
async def root():
    """根路径，返回前端页面"""
    try:
        with open("templates/index.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content)
    except FileNotFoundError:
        # 如果前端页面不存在，返回API基本信息
        return JSONResponse({
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "system": "API Supplier Dashboard Server (FastAPI)",
            "message": "前端页面未找到，请检查templates/index.html文件"
        })

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "system": "API Supplier Dashboard Server"
    }

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "system": "API Supplier Dashboard Server"
    }

@app.get("/api/search", response_model=SearchResponse)
async def search_api(
    q: str = Query(..., description="搜索关键词（原料品种名称）"),
    limit: int = Query(10, description="返回结果数量限制")
):
    """
    搜索原料品种接口
    
    Args:
        q: 搜索关键词（原料品种名称）
        limit: 返回结果数量限制（默认10）
    """
    try:
        if not q.strip():
            raise HTTPException(status_code=400, detail="搜索关键词不能为空")
        
        # 获取综合仪表板数据
        dashboard_data = dashboard.get_comprehensive_api_dashboard(q)
        
        # 返回响应数据
        return {
            "success": True,
            "query": q,
            "timestamp": datetime.now().isoformat(),
            "data": dashboard_data
        }
        
    except Exception as e:
        logger.error(f"搜索接口错误: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/basic_info/{api_name}")
async def get_basic_info(api_name: str = Path(..., description="原料品种名称")):
    """
    获取原料品种基本信息接口
    
    Args:
        api_name: 原料品种名称
    """
    try:
        basic_info = dashboard.get_api_basic_info(api_name)
        
        return {
            "success": True,
            "api_name": api_name,
            "timestamp": datetime.now().isoformat(),
            "data": basic_info
        }
        
    except Exception as e:
        logger.error(f"获取基本信息错误: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/activity_analysis/{api_name}")
async def get_activity_analysis(api_name: str = Path(..., description="原料品种名称")):
    """
    获取企业活跃度分析接口
    
    Args:
        api_name: 原料品种名称
    """
    try:
        activity_analysis = dashboard.calculate_supplier_activity(api_name)
        
        return {
            "success": True,
            "api_name": api_name,
            "timestamp": datetime.now().isoformat(),
            "data": activity_analysis
        }
        
    except Exception as e:
        logger.error(f"获取活跃度分析错误: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/supply_chain/{api_name}")
async def get_supply_chain(api_name: str = Path(..., description="原料品种名称")):
    """
    获取供应链网络接口
    
    Args:
        api_name: 原料品种名称
    """
    try:
        supply_chain_network = dashboard.get_api_supply_chain_network(api_name)
        
        return {
            "success": True,
            "api_name": api_name,
            "timestamp": datetime.now().isoformat(),
            "data": supply_chain_network
        }
        
    except Exception as e:
        logger.error(f"获取供应链网络错误: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/apis")
async def get_all_apis():
    """获取所有原料品种列表"""
    try:
        # 从数据库获取所有原料品种
        cursor = dashboard.sql_conn.cursor()
        cursor.execute("""
            SELECT DISTINCT variety_name 
            FROM registrations 
            WHERE variety_name IS NOT NULL AND variety_name != ''
            ORDER BY variety_name
        """)
        
        apis = [row[0] for row in cursor.fetchall()]
        
        return {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "data": {
                "total_count": len(apis),
                "apis": apis[:100]  # 限制返回数量
            }
        }
        
    except Exception as e:
        logger.error(f"获取原料品种列表错误: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    # 启动FastAPI服务器
    uvicorn.run(
        "fastapi_dashboard_server:app",
        host="127.0.0.1",
        port=8001,
        reload=True,
        log_level="info"
    )