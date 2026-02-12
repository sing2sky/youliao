from fastapi import APIRouter
from app.services.dashboard_service import DashboardService
from app.schemas.api_response import create_response


router = APIRouter()
dashboard_service = DashboardService()


@router.get("/summary")
async def get_dashboard_summary():
    """
    获取仪表盘核心KPI统计
    
    返回本月的新增、转A数据
    """
    try:
        kpi_summary = dashboard_service.get_kpi_summary()
        return create_response(data=kpi_summary, message="获取KPI统计成功")
    except Exception as e:
        return create_response(data=None, message=f"获取KPI统计失败: {e}", code=500)


@router.get("/search_penetration")
async def search_penetration(query: str):
    """
    实现双向穿透搜索
    
    根据输入内容，自动关联企业与品种数据
    """
    try:
        penetration_data = dashboard_service.search_penetration(query)
        return create_response(data=penetration_data, message="获取穿透数据成功")
    except Exception as e:
        return create_response(data=None, message=f"获取穿透数据失败: {e}", code=500)


@router.get("/variety_intelligence")
async def get_variety_intelligence(name: str):
    """
    获取品种深度穿透分析数据
    
    返回品种的状态分布、来源分布、时间分布和关联厂家信息
    """
    try:
        intelligence_data = dashboard_service.get_variety_intelligence(name)
        return create_response(data=intelligence_data, message="获取品种深度分析数据成功")
    except Exception as e:
        return create_response(data=None, message=f"获取品种深度分析数据失败: {e}", code=500)
