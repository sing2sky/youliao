from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.analyze_service import AnalyzeService
from app.schemas.api_response import create_response
import os
from typing import Dict, Any


router = APIRouter()
analyze_service = AnalyzeService()


@router.post("/analyze/excel")
async def analyze_excel_file(file: UploadFile = File(...)):
    """
    上传并分析Excel数据文件
    
    Args:
        file: Excel文件
    
    Returns:
        Dict[str, Any]: 分析结果
    """
    try:
        # 验证文件类型
        if not file.filename.endswith('.xlsx') and not file.filename.endswith('.xls'):
            raise HTTPException(status_code=400, detail="请上传Excel文件 (.xlsx 或 .xls)")
        
        # 保存上传的文件
        file_path = os.path.join(analyze_service.input_dir, file.filename)
        with open(file_path, 'wb') as f:
            content = await file.read()
            f.write(content)
        
        # 分析数据
        analysis_results = analyze_service.analyze_excel_data(file_path)
        
        # 生成图表
        analyze_service.generate_charts()
        
        return create_response(data=analysis_results, message="数据分析成功")
    except Exception as e:
        return create_response(data=None, message=f"数据分析失败: {str(e)}", code=500)


@router.get("/analyze/results")
async def get_analysis_results():
    """
    获取分析结果
    
    Returns:
        Dict[str, Any]: 分析结果
    """
    try:
        results = analyze_service.get_analysis_results()
        if not results:
            return create_response(data=None, message="暂无分析结果", code=404)
        return create_response(data=results, message="获取分析结果成功")
    except Exception as e:
        return create_response(data=None, message=f"获取分析结果失败: {str(e)}", code=500)


@router.get("/analyze/dashboard")
async def get_analysis_dashboard():
    """
    获取分析仪表盘HTML
    
    Returns:
        str: HTML内容
    """
    try:
        html_content = analyze_service.generate_dashboard_html()
        return create_response(data={"html": html_content}, message="获取仪表盘成功")
    except Exception as e:
        return create_response(data=None, message=f"获取仪表盘失败: {str(e)}", code=500)


@router.get("/analyze/chart/{chart_name}")
async def get_chart(chart_name: str):
    """
    获取指定图表的base64编码
    
    Args:
        chart_name: 图表名称
    
    Returns:
        Dict[str, str]: base64编码的图表
    """
    try:
        chart_base64 = analyze_service.get_chart_base64(chart_name)
        if not chart_base64:
            return create_response(data=None, message="图表不存在", code=404)
        return create_response(data={"base64": chart_base64}, message="获取图表成功")
    except Exception as e:
        return create_response(data=None, message=f"获取图表失败: {str(e)}", code=500)
