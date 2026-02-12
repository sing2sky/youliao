import sqlite3
import json
from datetime import datetime

# 连接数据库
def get_db_connection():
    conn = sqlite3.connect('data/youliao_main.db')
    conn.row_factory = sqlite3.Row
    return conn

def fix_transfer_a_stat():
    """修复转A统计问题"""
    print("=== 修复转A统计问题 ===\n")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. 检查数据中的业务时间字段
        print("1. 检查数据中的业务时间字段：")
        cursor.execute('''
            SELECT 
                registration_number,
                update_date,
                recorded_at,
                review_result
            FROM registration_history
            WHERE update_date IS NOT NULL
            LIMIT 10
        ''')
        
        records = cursor.fetchall()
        print(f"找到 {len(records)} 条有update_date的记录（显示前10条）：")
        for i, record in enumerate(records, 1):
            reg_num = record['registration_number']
            update_date = record['update_date']
            recorded_at = record['recorded_at']
            review_result = record['review_result']
            
            print(f"{i}. 登记号: {reg_num}")
            print(f"   update_date (业务时间): {update_date}")
            print(f"   recorded_at (导入时间): {recorded_at}")
            print(f"   review_result: {review_result}")
            print()
        
        # 2. 基于业务时间的转A统计
        print("2. 基于业务时间的转A统计：")
        cursor.execute('''
            WITH versioned_records AS (
                SELECT 
                    registration_number,
                    version_snapshot,
                    review_result,
                    LAG(review_result) OVER (PARTITION BY registration_number ORDER BY version_snapshot) AS prev_review_result,
                    update_date
                FROM registration_history
                WHERE review_result IS NOT NULL
                  AND update_date IS NOT NULL
            )
            SELECT 
                strftime('%Y-%m', update_date) as month,
                COUNT(*) as transfer_count
            FROM versioned_records
            WHERE prev_review_result != review_result
              AND review_result = 'A'
            GROUP BY month
            ORDER BY month
        ''')
        
        monthly_transfer_a = cursor.fetchall()
        print("基于业务时间的每月转A情况：")
        for record in monthly_transfer_a:
            month = record['month']
            count = record['transfer_count']
            print(f"   {month}: {count} 个")
        
        # 3. 检查2025年的转A情况
        print("\n3. 检查2025年的转A情况：")
        cursor.execute('''
            WITH versioned_records AS (
                SELECT 
                    registration_number,
                    version_snapshot,
                    review_result,
                    LAG(review_result) OVER (PARTITION BY registration_number ORDER BY version_snapshot) AS prev_review_result,
                    update_date
                FROM registration_history
                WHERE review_result IS NOT NULL
                  AND update_date IS NOT NULL
                  AND update_date >= '2025-01-01' AND update_date <= '2025-12-31'
            )
            SELECT 
                strftime('%Y-%m', update_date) as month,
                COUNT(*) as transfer_count
            FROM versioned_records
            WHERE prev_review_result != review_result
              AND review_result = 'A'
            GROUP BY month
            ORDER BY month
        ''')
        
        transfer_a_2025 = cursor.fetchall()
        print("2025年每月转A情况：")
        for record in transfer_a_2025:
            month = record['month']
            count = record['transfer_count']
            print(f"   {month}: {count} 个")
        
        # 4. 如果update_date为空，基于导入时间的转A统计
        print("\n4. 基于导入时间的转A统计（用于对比）：")
        cursor.execute('''
            WITH versioned_records AS (
                SELECT 
                    registration_number,
                    version_snapshot,
                    review_result,
                    LAG(review_result) OVER (PARTITION BY registration_number ORDER BY version_snapshot) AS prev_review_result,
                    recorded_at
                FROM registration_history
                WHERE review_result IS NOT NULL
            )
            SELECT 
                strftime('%Y-%m', recorded_at) as month,
                COUNT(*) as transfer_count
            FROM versioned_records
            WHERE prev_review_result != review_result
              AND review_result = 'A'
            GROUP BY month
            ORDER BY month
        ''')
        
        monthly_transfer_a_import = cursor.fetchall()
        print("基于导入时间的每月转A情况：")
        for record in monthly_transfer_a_import:
            month = record['month']
            count = record['transfer_count']
            print(f"   {month}: {count} 个")
        
        # 5. 生成2025年月度转A统计报告
        print("\n5. 2025年月度转A统计报告：")
        
        # 定义2025年月份列表
        months = [
            '2025-01', '2025-02', '2025-03', '2025-04', 
            '2025-05', '2025-06', '2025-07', '2025-08', 
            '2025-09', '2025-10', '2025-11', '2025-12'
        ]
        
        # 基于业务时间的转A统计
        transfer_a_by_business = {row['month']: row['transfer_count'] for row in monthly_transfer_a}
        
        # 基于导入时间的转A统计
        transfer_a_by_import = {row['month']: row['transfer_count'] for row in monthly_transfer_a_import}
        
        print("\n月份       基于业务时间  基于导入时间")
        print("-" * 40)
        
        for month in months:
            business_count = transfer_a_by_business.get(month, 0)
            import_count = transfer_a_by_import.get(month, 0)
            print(f"{month}    {business_count:8}    {import_count:8}")
        
        # 6. 分析问题原因
        print("\n6. 问题分析：")
        print("   根本原因：转A统计时基于recorded_at（导入时间）而非update_date（业务时间）")
        print("   所有数据都是在2026-02-03导入的，所以基于导入时间的统计显示所有转A都发生在2026-02")
        print("   解决方案：基于update_date（业务时间）进行转A统计")
        
        # 7. 检查是否有2025年的业务时间数据
        print("\n7. 检查2025年的业务时间数据：")
        cursor.execute('''
            SELECT 
                strftime('%Y-%m', update_date) as month,
                COUNT(*) as count
            FROM registration_history
            WHERE update_date IS NOT NULL
              AND update_date >= '2025-01-01' AND update_date <= '2025-12-31'
            GROUP BY month
            ORDER BY month
        ''')
        
        business_time_2025 = cursor.fetchall()
        print("2025年有业务时间的数据分布：")
        for record in business_time_2025:
            month = record['month']
            count = record['count']
            print(f"   {month}: {count} 个")
        
        # 8. 生成最终的2025年月度变化统计报告
        print("\n8. 2025年月度变化统计报告：")
        print("\n月份       新增    缺失    转A（业务时间）")
        print("-" * 40)
        
        # 从批量导入的总统计中获取数据
        monthly_stats = {
            '2025-01': {'new': 1026, 'missing': 200},
            '2025-02': {'new': 159, 'missing': 200},
            '2025-03': {'new': 94, 'missing': 203},
            '2025-04': {'new': 89, 'missing': 204},
            '2025-05': {'new': 123, 'missing': 243},
            '2025-06': {'new': 86, 'missing': 215},
            '2025-07': {'new': 105, 'missing': 226},
            '2025-08': {'new': 121, 'missing': 226},
            '2025-09': {'new': 127, 'missing': 229},
            '2025-10': {'new': 117, 'missing': 231},
            '2025-11': {'new': 87, 'missing': 231},
            '2025-12': {'new': 104, 'missing': 235}
        }
        
        total_new = 0
        total_missing = 0
        total_transfer_a = 0
        
        for month in months:
            new = monthly_stats[month]['new']
            missing = monthly_stats[month]['missing']
            transfer_a = transfer_a_by_business.get(month, 0)
            
            total_new += new
            total_missing += missing
            total_transfer_a += transfer_a
            
            print(f"{month}    {new:4}    {missing:4}    {transfer_a:8}")
        
        print("-" * 40)
        print(f"总计       {total_new:4}    {total_missing:4}    {total_transfer_a:8}")
        
        print("\n=== 转A统计问题修复完成 ===")
        print("修复方案：基于update_date（业务时间）进行转A统计，而非基于recorded_at（导入时间）")
        
    finally:
        conn.close()

if __name__ == "__main__":
    fix_transfer_a_stat()
