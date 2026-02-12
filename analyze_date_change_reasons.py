import sqlite3
import json
from datetime import datetime

# 连接数据库
def get_db_connection():
    conn = sqlite3.connect('data/youliao_main.db')
    conn.row_factory = sqlite3.Row
    return conn

def analyze_date_change_reasons():
    """分析2025年更新日期变动的记录字段变更情况"""
    print("=== 分析2025年更新日期变动的记录字段变更情况 ===\n")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 定义属性分类
        company_attributes = ['company_name', 'company_address', 'product_source']
        individual_attributes = ['variety_name', 'package_specification', 'strength_specification', 'review_result', 'remarks']
        
        # 1. 统计2025年更新日期变动的记录
        print("1. 统计2025年更新日期变动的记录：")
        cursor.execute('''
            SELECT 
                COUNT(*) as total_count
            FROM registration_history
            WHERE update_date IS NOT NULL
              AND update_date >= '2025-01-01' AND update_date <= '2025-12-31'
              AND changed_fields IS NOT NULL
        ''')
        
        total_count = cursor.fetchone()[0]
        print(f"2025年有更新日期的记录数: {total_count} 个")
        
        # 2. 分析字段变更情况
        print("\n2. 分析字段变更情况：")
        cursor.execute('''
            SELECT 
                changed_fields,
                COUNT(*) as count
            FROM registration_history
            WHERE update_date IS NOT NULL
              AND update_date >= '2025-01-01' AND update_date <= '2025-12-31'
              AND changed_fields IS NOT NULL
            GROUP BY changed_fields
            ORDER BY count DESC
            LIMIT 20
        ''')
        
        field_changes = cursor.fetchall()
        print("字段变更组合（显示前20种）：")
        print("\n变更字段组合                                数量")
        print("-" * 60)
        
        for row in field_changes:
            changed_fields = row['changed_fields']
            count = row['count']
            try:
                fields = json.loads(changed_fields)
                field_str = ', '.join(fields)
                if len(field_str) > 40:
                    field_str = field_str[:37] + '...'
                print(f"{field_str:40}    {count:6}")
            except:
                print(f"{changed_fields[:40]}...    {count:6}")
        
        # 3. 分类统计企业属性和个体属性变更
        print("\n3. 分类统计企业属性和个体属性变更：")
        
        # 企业属性变更统计
        cursor.execute('''
            SELECT 
                COUNT(*) as count
            FROM registration_history
            WHERE update_date IS NOT NULL
              AND update_date >= '2025-01-01' AND update_date <= '2025-12-31'
              AND changed_fields IS NOT NULL
              AND (changed_fields LIKE '%company_name%' OR changed_fields LIKE '%company_address%' OR changed_fields LIKE '%product_source%')
        ''')
        
        company_change_count = cursor.fetchone()[0]
        
        # 个体属性变更统计
        cursor.execute('''
            SELECT 
                COUNT(*) as count
            FROM registration_history
            WHERE update_date IS NOT NULL
              AND update_date >= '2025-01-01' AND update_date <= '2025-12-31'
              AND changed_fields IS NOT NULL
              AND (changed_fields LIKE '%variety_name%' OR changed_fields LIKE '%package_specification%' OR 
                   changed_fields LIKE '%strength_specification%' OR changed_fields LIKE '%review_result%' OR 
                   changed_fields LIKE '%remarks%')
        ''')
        
        individual_change_count = cursor.fetchone()[0]
        
        # 同时包含企业和个体属性变更的统计
        cursor.execute('''
            SELECT 
                COUNT(*) as count
            FROM registration_history
            WHERE update_date IS NOT NULL
              AND update_date >= '2025-01-01' AND update_date <= '2025-12-31'
              AND changed_fields IS NOT NULL
              AND (changed_fields LIKE '%company_name%' OR changed_fields LIKE '%company_address%' OR changed_fields LIKE '%product_source%')
              AND (changed_fields LIKE '%variety_name%' OR changed_fields LIKE '%package_specification%' OR 
                   changed_fields LIKE '%strength_specification%' OR changed_fields LIKE '%review_result%' OR 
                   changed_fields LIKE '%remarks%')
        ''')
        
        mixed_change_count = cursor.fetchone()[0]
        
        print(f"企业属性变更记录数: {company_change_count} 个")
        print(f"个体属性变更记录数: {individual_change_count} 个")
        print(f"同时包含企业和个体属性变更的记录数: {mixed_change_count} 个")
        print(f"仅企业属性变更的记录数: {company_change_count - mixed_change_count} 个")
        print(f"仅个体属性变更的记录数: {individual_change_count - mixed_change_count} 个")
        
        # 4. 月度分析
        print("\n4. 月度分析：")
        cursor.execute('''
            SELECT 
                strftime('%Y-%m', update_date) as month,
                COUNT(*) as total_count,
                SUM(CASE WHEN changed_fields LIKE '%company_name%' OR changed_fields LIKE '%company_address%' OR changed_fields LIKE '%product_source%' THEN 1 ELSE 0 END) as company_change,
                SUM(CASE WHEN changed_fields LIKE '%variety_name%' OR changed_fields LIKE '%package_specification%' OR 
                          changed_fields LIKE '%strength_specification%' OR changed_fields LIKE '%review_result%' OR 
                          changed_fields LIKE '%remarks%' THEN 1 ELSE 0 END) as individual_change
            FROM registration_history
            WHERE update_date IS NOT NULL
              AND update_date >= '2025-01-01' AND update_date <= '2025-12-31'
              AND changed_fields IS NOT NULL
            GROUP BY month
            ORDER BY month
        ''')
        
        monthly_data = cursor.fetchall()
        
        # 定义2025年月份列表
        months = [
            '2025-01', '2025-02', '2025-03', '2025-04', 
            '2025-05', '2025-06', '2025-07', '2025-08', 
            '2025-09', '2025-10', '2025-11', '2025-12'
        ]
        
        # 构建月度数据字典
        monthly_dict = {}
        for row in monthly_data:
            monthly_dict[row['month']] = {
                'total': row['total_count'],
                'company': row['company_change'],
                'individual': row['individual_change']
            }
        
        print("\n月份       总变更数  企业属性变更  个体属性变更")
        print("-" * 60)
        
        for month in months:
            data = monthly_dict.get(month, {'total': 0, 'company': 0, 'individual': 0})
            print(f"{month}    {data['total']:6}    {data['company']:10}    {data['individual']:10}")
        
        # 5. 分析review_result变更与日期变动的关系
        print("\n5. 分析review_result变更与日期变动的关系：")
        cursor.execute('''
            SELECT 
                review_result,
                COUNT(*) as count
            FROM registration_history
            WHERE update_date IS NOT NULL
              AND update_date >= '2025-01-01' AND update_date <= '2025-12-31'
              AND changed_fields IS NOT NULL
              AND changed_fields LIKE '%review_result%'
            GROUP BY review_result
        ''')
        
        review_changes = cursor.fetchall()
        print("含review_result变更的记录状态分布：")
        for row in review_changes:
            review_result = row['review_result'] or 'NULL'
            count = row['count']
            print(f"   {review_result}: {count} 个")
        
        # 6. 分析具体的变更原因
        print("\n6. 分析具体的变更原因：")
        cursor.execute('''
            SELECT 
                registration_number,
                changed_fields,
                update_date,
                review_result,
                company_name,
                variety_name
            FROM registration_history
            WHERE update_date IS NOT NULL
              AND update_date >= '2025-01-01' AND update_date <= '2025-12-31'
              AND changed_fields IS NOT NULL
            LIMIT 10
        ''')
        
        sample_records = cursor.fetchall()
        print("样本记录分析（显示前10条）：")
        for i, record in enumerate(sample_records, 1):
            reg_num = record['registration_number']
            changed_fields = record['changed_fields']
            update_date = record['update_date']
            review_result = record['review_result']
            company_name = record['company_name']
            variety_name = record['variety_name']
            
            try:
                fields = json.loads(changed_fields)
                field_str = ', '.join(fields)
            except:
                field_str = changed_fields
            
            print(f"\n{i}. 登记号: {reg_num}")
            print(f"   变更日期: {update_date}")
            print(f"   审批结果: {review_result}")
            print(f"   企业名称: {company_name[:30]}{'...' if len(company_name) > 30 else ''}")
            print(f"   品种名称: {variety_name[:30]}{'...' if len(variety_name) > 30 else ''}")
            print(f"   变更字段: {field_str}")
        
        # 7. 统计各类型变更的比例
        print("\n7. 统计各类型变更的比例：")
        total_analyzed = sum([row['count'] for row in field_changes])
        
        # 计算各类型变更的数量
        only_company = company_change_count - mixed_change_count
        only_individual = individual_change_count - mixed_change_count
        both = mixed_change_count
        
        print(f"仅企业属性变更: {only_company} 个 ({only_company/total_analyzed*100:.1f}%)")
        print(f"仅个体属性变更: {only_individual} 个 ({only_individual/total_analyzed*100:.1f}%)")
        print(f"同时变更: {both} 个 ({both/total_analyzed*100:.1f}%)")
        
        # 8. 分析日期变动的可能原因
        print("\n8. 分析日期变动的可能原因：")
        print("\n基于数据分析的日期变动原因推测：")
        
        if individual_change_count > company_change_count:
            print("1. 个体属性变更为主：")
            print("   - 药品注册审批状态更新（review_result变更）")
            print("   - 品种信息修正（如规格、包装等）")
            print("   - 审批流程进展导致的更新日期变动")
        else:
            print("1. 企业属性变更为主：")
            print("   - 企业信息变更（如名称、地址）")
            print("   - 生产场地变更")
            print("   - 产品来源信息更新")
        
        if mixed_change_count > only_company and mixed_change_count > only_individual:
            print("\n2. 综合变更较多：")
            print("   - 企业重组或并购导致的一系列变更")
            print("   - 产品生产线调整")
            print("   - 监管要求变更导致的全面信息更新")
        
        # 9. 生成总结报告
        print("\n9. 总结报告：")
        print("\n=== 2025年更新日期变动分析报告 ===")
        print(f"1. 总分析记录数: {total_count} 个")
        print(f"2. 企业属性变更: {company_change_count} 个 ({company_change_count/total_count*100:.1f}%)")
        print(f"3. 个体属性变更: {individual_change_count} 个 ({individual_change_count/total_count*100:.1f}%)")
        print(f"4. 综合变更: {mixed_change_count} 个 ({mixed_change_count/total_count*100:.1f}%)")
        
        # 分析主要变更类型
        if field_changes:
            top_change = field_changes[0]
            try:
                top_fields = json.loads(top_change['changed_fields'])
                print(f"\n5. 最常见的变更类型: {', '.join(top_fields)} ({top_change['count']}次)")
            except:
                print(f"\n5. 最常见的变更类型: {top_change['changed_fields']} ({top_change['count']}次)")
        
        print("\n6. 日期变动的主要原因推测：")
        print("   - 审批流程进展：药品注册审批状态更新导致的日期变动")
        print("   - 信息修正：企业或产品信息的修正和更新")
        print("   - 监管要求：满足新的监管要求进行的信息更新")
        print("   - 企业变动：企业自身变化（如并购、搬迁）导致的信息变更")
        print("   - 产品调整：产品规格、包装等方面的调整")
        
        print("\n=== 分析完成 ===")
        
    finally:
        conn.close()

if __name__ == "__main__":
    analyze_date_change_reasons()
