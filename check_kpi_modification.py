#!/usr/bin/env python3
"""
检查KPI统计修改是否成功，确保不包含消失品种统计
"""

import os


def check_file_modification():
    """
    检查dashboard_service.py文件的修改情况
    """
    print("=== 检查KPI统计修改 ===")
    
    file_path = 'backend/app/services/dashboard_service.py'
    
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        return False
    
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 检查_calculate_kpi_for_period方法
    in_calculate_method = False
    has_disappeared_code = False
    has_correct_return = False
    
    for i, line in enumerate(lines, 1):
        line_content = line.strip()
        
        # 检查是否进入_calculate_kpi_for_period方法
        if 'def _calculate_kpi_for_period' in line_content:
            in_calculate_method = True
        
        # 检查是否退出方法
        if in_calculate_method and line_content == '}':
            in_calculate_method = False
        
        # 检查是否包含消失品种统计代码
        if in_calculate_method and ('MISSING' in line_content or 'disappeared' in line_content):
            has_disappeared_code = True
            print(f"❌ 第{i}行包含消失品种统计代码: {line_content}")
        
        # 检查返回语句
        if 'return {' in line_content:
            # 检查返回的内容
            j = i
            while j < len(lines) and '}' not in lines[j]:
                if 'disappeared' in lines[j]:
                    has_disappeared_code = True
                    print(f"❌ 第{j}行返回字典包含disappeared: {lines[j].strip()}")
                j += 1
            
            # 检查返回的是否只有new和transfer_a
            return_block = ''.join(lines[i-1:j])
            if 'new' in return_block and 'transfer_a' in return_block and 'disappeared' not in return_block:
                has_correct_return = True
    
    # 检查环比计算
    has_correct_change_rates = False
    for i, line in enumerate(lines, 1):
        if 'for key in [' in line:
            if 'new' in line and 'transfer_a' in line and 'disappeared' not in line:
                has_correct_change_rates = True
            else:
                print(f"❌ 第{i}行环比计算包含disappeared: {line.strip()}")
    
    print("\n=== 检查结果 ===")
    if not has_disappeared_code:
        print("✅ 成功: 移除了所有消失品种统计代码")
    else:
        print("❌ 失败: 仍然包含消失品种统计代码")
    
    if has_correct_return:
        print("✅ 成功: 返回字典只包含new和transfer_a")
    else:
        print("❌ 失败: 返回字典结构不正确")
    
    if has_correct_change_rates:
        print("✅ 成功: 环比计算只包含new和transfer_a")
    else:
        print("❌ 失败: 环比计算结构不正确")
    
    all_correct = not has_disappeared_code and has_correct_return and has_correct_change_rates
    
    if all_correct:
        print("\n🎉 所有检查通过！核心KPI统计已成功移除消失品种统计。")
    else:
        print("\n❌ 部分检查失败，请检查代码。")
    
    return all_correct


if __name__ == "__main__":
    check_file_modification()
