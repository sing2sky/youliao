from typing import Optional, Any, Dict
from pydantic import BaseModel


class ApiResponse(BaseModel):
    """
    统一的API响应模型
    """
    code: int = 200
    message: str = "Success"
    data: Optional[Any] = None
    meta: Optional[Dict[str, Any]] = None


class PaginationMeta(BaseModel):
    """
    分页元数据模型
    """
    page: int
    page_size: int
    total: int
    total_pages: int


class PaginatedResponse(ApiResponse):
    """
    分页响应模型
    """
    meta: Optional[PaginationMeta] = None


# 响应工具函数
def create_response(
    data: Optional[Any] = None,
    message: str = "Success",
    code: int = 200,
    meta: Optional[Dict[str, Any]] = None
) -> ApiResponse:
    """
    创建统一的API响应
    
    Args:
        data: 响应数据
        message: 响应消息
        code: 响应代码
        meta: 元数据
    
    Returns:
        ApiResponse: 统一响应对象
    """
    return ApiResponse(
        code=code,
        message=message,
        data=data,
        meta=meta
    )


def create_paginated_response(
    data: Any,
    page: int,
    page_size: int,
    total: int,
    message: str = "Success",
    code: int = 200
) -> PaginatedResponse:
    """
    创建分页响应
    
    Args:
        data: 响应数据
        page: 当前页码
        page_size: 每页大小
        total: 总记录数
        message: 响应消息
        code: 响应代码
    
    Returns:
        PaginatedResponse: 分页响应对象
    """
    total_pages = (total + page_size - 1) // page_size
    
    return PaginatedResponse(
        code=code,
        message=message,
        data=data,
        meta=PaginationMeta(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages
        )
    )
