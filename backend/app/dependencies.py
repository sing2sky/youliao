from typing import Optional
from fastapi import Query


def pagination(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页大小")
) -> dict:
    """
    分页依赖
    
    Args:
        page: 页码，默认1
        page_size: 每页大小，默认20，最大100
    
    Returns:
        dict: 包含页码和每页大小的字典
    """
    return {
        "page": page,
        "page_size": page_size
    }
