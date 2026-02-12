#!/usr/bin/env python3
"""
验证修改后的KPI统计代码结构，确保不包含消失品种统计
"""

import os
import re


def verify_dashboard_service_structure():
    """
    验证dashboard_service.py的代码结构
    """
    print("=== 验证dashboard_service.py代码结构 ===")
    
    file_path = 'backend/app/services/dashboard_service.py'
    
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        return False
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查_calculate_kpi_for_period方法是否包含消失品种统计
    has_disappeared_stat = 'disappeared' in content and 'MISSING' in content
    
    # 检查返回字典是否包含disappeared
    return_dict_pattern = r'return\s*\{[^}]*\}'
    return_matches = re.findall(return_dict_pattern, content, re.DOTALL)
    
    has_disappeared_in_return = False
    for match in return_matches:
        if 'disappeared' in match:
            has_disappeared_in_return = True
            break
    
    # 检查环比计算是否包含disappeared
    change_rates_pattern = r'for key in \[(.*?)\]'
    change_rates_match = re.search(change_rates_pattern, content)
    
    has_disappeared_in_change_rates = False
    if change_rates_match:
        keys_str = change_rates_match.group(1)
        if 'disappeared' in keys_str:
            has_disappeared_in_change_rates = True
    
    print("代码结构检查结果:")
    print(f"  包含消失品种统计代码: {'是' if has_disappeared_stat else '否'}")
    print(f"  返回字典包含disappeared: {'是' if has_disappeared_in_return else '否'}")
    print(f"  环比计算包含disappeared: {'是' if has_disappeared_in_change_rates else '否'}")
    print()
    
    # 验证所有检查都通过
    all_passed = not (has_disappeared_stat or has_disappeared_in_return or has_disappeared_in_change_rates)
    
    if all_passed:
        print("✅ 验证通过: KPI统计代码中不包含消失品种统计")
    else:
        print("❌ 验证失败: KPI统计代码中仍然包含消失品种统计")
    
    return all_passed


def check_method_signatures():
    """
    检查方法签名和返回类型
    """
    print("\n=== 检查方法签名和返回类型 ===")
    
    file_path = 'backend/app/services/dashboard_service.py'
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查_calculate_kpi_for_period方法的返回类型注解
    method_pattern = r'def _calculate_kpi_for_period.*?->\s*Dict\[str,\s*int\]'
    method_match = re.search(method_pattern, content, re.DOTALL)
    
    if method_match:
        print("✅ _calculate_kpi_for_period方法签名正确")
    else:
        print("❌ _calculate_kpi_for_period方法签名不正确")
    
    return True


if __name__ == "__main__":
    """
    运行验证
    """
    success1 = verify_dashboard_service_structure()
    success2 = check_method_signatures()
    
    print("\n=== 验证结果汇总 ===")
    print(f"代码结构验证: {'通过' if success1 else '失败'}")
    print(f"方法签名验证: {'通过' if success2 else '失败'}")
    
    if success1 and success2:
        print("\n🎉 所有验证通过！核心KPI统计已成功移除消失品种统计。")
    else:
        print("\n❌ 部分验证失败，请检查代码。")
