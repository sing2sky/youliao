from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any
from app.services.variety_service import VarietyService

router = APIRouter(prefix="/variety", tags=["variety"])
variety_service = VarietyService()


def create_response(data: Any = None, message: str = "", code: int = 200) -> Dict[str, Any]:
    """
    创建统一的响应格式
    
    Args:
        data: 响应数据
        message: 响应消息
        code: 响应代码
    
    Returns:
        Dict[str, Any]: 统一格式的响应
    """
    return {
        "code": code,
        "message": message,
        "data": data
    }


@router.get("/analysis")
async def get_variety_analysis(name: str = Query(..., description="品种名称")):
    """
    获取品种深度分析数据
    
    Args:
        name: 品种名称
    
    Returns:
        Dict[str, Any]: 包含品种深度分析数据的响应
    """
    try:
        analysis_data = variety_service.get_variety_analysis(name)
        return create_response(data=analysis_data, message="获取品种深度分析成功")
    except Exception as e:
        return create_response(data=None, message=f"获取品种深度分析失败: {e}", code=500)


@router.get("/hot")
async def get_hot_varieties():
    """
    获取热门品种列表
    
    Returns:
        Dict[str, Any]: 包含热门品种列表的响应
    """
    try:
        hot_varieties = variety_service.get_hot_varieties()
        return create_response(data=hot_varieties, message="获取热门品种列表成功")
    except Exception as e:
        return create_response(data=None, message=f"获取热门品种列表失败: {e}", code=500)


@router.post("/clear_cache")
async def clear_variety_cache():
    """
    清除品种分析缓存
    
    Returns:
        Dict[str, Any]: 清除缓存的响应
    """
    try:
        variety_service.clear_cache()
        return create_response(message="清除品种分析缓存成功")
    except Exception as e:
        return create_response(data=None, message=f"清除品种分析缓存失败: {e}", code=500)
