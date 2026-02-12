#!/usr/bin/env python3
"""
测试修改后的KPI统计功能，确保不包含消失品种统计
"""

from backend.app.services.dashboard_service import DashboardService


def test_kpi_summary():
    """
    测试KPI统计摘要功能
    """
    print("=== 测试KPI统计摘要功能 ===")
    
    # 初始化服务
    service = DashboardService()
    
    # 获取KPI摘要
    kpi_summary = service.get_kpi_summary()
    
    print("本月数据:")
    print(f"  时间段: {kpi_summary['current_month']['period']}")
    print(f"  数据: {kpi_summary['current_month']['data']}")
    print()
    
    print("上月数据:")
    print(f"  时间段: {kpi_summary['previous_month']['period']}")
    print(f"  数据: {kpi_summary['previous_month']['data']}")
    print()
    
    print("环比数据:")
    print(f"  {kpi_summary['change_rates']}")
    print()
    
    # 验证数据结构
    current_data_keys = list(kpi_summary['current_month']['data'].keys())
    previous_data_keys = list(kpi_summary['previous_month']['data'].keys())
    change_rates_keys = list(kpi_summary['change_rates'].keys())
    
    print("数据结构验证:")
    print(f"  本月数据键: {current_data_keys}")
    print(f"  上月数据键: {previous_data_keys}")
    print(f"  环比数据键: {change_rates_keys}")
    print()
    
    # 检查是否包含消失品种数据
    has_disappeared = 'disappeared' in current_data_keys or 'disappeared' in previous_data_keys or 'disappeared' in change_rates_keys
    
    if not has_disappeared:
        print("✅ 测试通过: KPI统计中不包含消失品种数据")
    else:
        print("❌ 测试失败: KPI统计中仍然包含消失品种数据")
    
    print()
    return not has_disappeared


def test_calculate_kpi():
    """
    测试KPI计算功能
    """
    print("=== 测试KPI计算功能 ===")
    
    from datetime import date
    
    # 初始化服务
    service = DashboardService()
    
    # 测试当前月份
    today = date.today()
    start_date = date(today.year, today.month, 1)
    end_date = date(today.year, today.month, min(28, today.day))
    
    # 计算KPI
    kpi_data = service._calculate_kpi_for_period(start_date, end_date)
    
    print(f"测试时间段: {start_date} ~ {end_date}")
    print(f"计算结果: {kpi_data}")
    print()
    
    # 验证数据结构
    data_keys = list(kpi_data.keys())
    print(f"数据键: {data_keys}")
    
    # 检查是否包含消失品种数据
    has_disappeared = 'disappeared' in data_keys
    
    if not has_disappeared:
        print("✅ 测试通过: KPI计算中不包含消失品种数据")
    else:
        print("❌ 测试失败: KPI计算中仍然包含消失品种数据")
    
    print()
    return not has_disappeared


if __name__ == "__main__":
    """
    运行测试
    """
    test1_passed = test_kpi_summary()
    test2_passed = test_calculate_kpi()
    
    print("=== 测试结果汇总 ===")
    print(f"KPI摘要测试: {'通过' if test1_passed else '失败'}")
    print(f"KPI计算测试: {'通过' if test2_passed else '失败'}")
    
    if test1_passed and test2_passed:
        print("\n🎉 所有测试通过！核心KPI统计已成功移除消失品种统计。")
    else:
        print("\n❌ 部分测试失败，请检查代码。")
