from backend.app.services.dashboard_service import DashboardService
from backend.app.schemas.api_response import create_response, create_paginated_response


print("=== 测试API服务架构 ===")

# 测试DashboardService
dashboard_service = DashboardService()

print("\n1. 测试get_kpi_summary()方法")
try:
    kpi_summary = dashboard_service.get_kpi_summary()
    print(f"本月数据: {kpi_summary['current_month']['data']}")
    print(f"上月数据: {kpi_summary['previous_month']['data']}")
    print(f"环比: {kpi_summary['change_rates']}")
    print("✅ get_kpi_summary()测试通过")
except Exception as e:
    print(f"❌ get_kpi_summary()测试失败: {e}")

print("\n2. 测试get_recent_trends()方法")
try:
    recent_trends = dashboard_service.get_recent_trends()
    print(f"获取到 {len(recent_trends)} 条趋势记录")
    if recent_trends:
        print(f"第一条记录: {recent_trends[0]['registration_number']} - {recent_trends[0]['variety_name']}")
        print(f"状态标签: {recent_trends[0]['status_label']}, 颜色: {recent_trends[0]['status_color']}")
    print("✅ get_recent_trends()测试通过")
except Exception as e:
    print(f"❌ get_recent_trends()测试失败: {e}")

print("\n3. 测试VO映射功能")
try:
    # 测试不同状态的映射
    test_cases = ['A', 'I', 'N', None]
    for case in test_cases:
        mapped = dashboard_service._map_review_result(case)
        print(f"状态 '{case}' -> 标签: {mapped['status_label']}, 颜色: {mapped['status_color']}")
    print("✅ VO映射测试通过")
except Exception as e:
    print(f"❌ VO映射测试失败: {e}")

print("\n4. 测试API响应模型")
try:
    # 测试普通响应
    test_data = {"message": "Test data"}
    response = create_response(data=test_data)
    print(f"普通响应: {response.model_dump()}")
    
    # 测试分页响应
    paginated_data = [f"Item {i}" for i in range(10)]
    paginated_response = create_paginated_response(
        data=paginated_data,
        page=1,
        page_size=20,
        total=100
    )
    print(f"分页响应: {paginated_response.model_dump()}")
    print("✅ API响应模型测试通过")
except Exception as e:
    print(f"❌ API响应模型测试失败: {e}")

print("\n=== 测试完成 ===")
