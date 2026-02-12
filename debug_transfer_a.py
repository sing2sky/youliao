
import sqlite3
import json
from datetime import datetime

# 连接数据库
def get_db_connection():
    conn = sqlite3.connect('data/youliao_main.db')
    conn.row_factory = sqlite3.Row
    return conn

def debug_transfer_a():
    """调试转A统计问题"""
    print("=== 调试转A统计问题 ===\n")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. 检查历史记录中的转A情况
        print("1. 检查历史记录中的转A情况：")
        cursor.execute('''
            SELECT 
                registration_number,
                version_snapshot,
                review_result,
                LAG(review_result) OVER (PARTITION BY registration_number ORDER BY version_snapshot) AS prev_review_result,
                change_type,
                recorded_at
            FROM registration_history
            WHERE review_result = 'A'
            LIMIT 20
        ''')
        
        records = cursor.fetchall()
        print(f"找到 {len(records)} 条review_result为'A'的记录（显示前20条）：")
        for i, record in enumerate(records, 1):
            reg_num = record['registration_number']
            version = record['version_snapshot']
            review_result = record['review_result']
            prev_review_result = record['prev_review_result']
            change_type = record['change_type']
            recorded_at = record['recorded_at']
            
            print(f"\n{i}. 登记号: {reg_num}")
            print(f"   版本号: {version}")
            print(f"   当前状态: {review_result}")
            print(f"   之前状态: {prev_review_result}")
            print(f"   变更类型: {change_type}")
            print(f"   记录时间: {recorded_at}")
        
        # 2. 检查转A的具体情况
        print("\n2. 检查转A的具体情况：")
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
                registration_number,
                version_snapshot,
                prev_review_result AS old_status,
                review_result AS new_status,
                recorded_at
            FROM versioned_records
            WHERE prev_review_result != review_result
              AND review_result = 'A'
            LIMIT 20
        ''')
        
        transfer_a_records = cursor.fetchall()
        print(f"找到 {len(transfer_a_records)} 条转A记录（显示前20条）：")
        for i, record in enumerate(transfer_a_records, 1):
            reg_num = record['registration_number']
            version = record['version_snapshot']
            old_status = record['old_status']
            new_status = record['new_status']
            recorded_at = record['recorded_at']
            
            print(f"\n{i}. 登记号: {reg_num}")
            print(f"   版本号: {version}")
            print(f"   状态变更: {old_status} → {new_status}")
            print(f"   记录时间: {recorded_at}")
        
        # 3. 检查每月的转A情况
        print("\n3. 检查每月的转A情况：")
        cursor.execute('''
            WITH versioned_records AS (
                SELECT 
                    registration_number,
                    version_snapshot,
                    review_result,
                    LAG(review_result) OVER (PARTITION BY registration_number ORDER BY version_snapshot) AS prev_review_result,
                    strftime('%Y-%m', recorded_at) as month
                FROM registration_history
                WHERE review_result IS NOT NULL
            )
            SELECT 
                month,
                COUNT(*) as transfer_count
            FROM versioned_records
            WHERE prev_review_result != review_result
              AND review_result = 'A'
            GROUP BY month
            ORDER BY month
        ''')
        
        monthly_transfer_a = cursor.fetchall()
        print("每月转A情况：")
        for record in monthly_transfer_a:
            month = record['month']
            count = record['transfer_count']
            print(f"   {month}: {count} 个")
        
        # 4. 检查数据质量问题
        print("\n4. 检查数据质量问题：")
        
        # 检查review_result为空的情况
        cursor.execute("SELECT COUNT(*) FROM registration_history WHERE review_result IS NULL")
        null_review_result = cursor.fetchone()[0]
        print(f"   review_result为空的记录数: {null_review_result}")
        
        # 检查review_result的分布
        cursor.execute("SELECT review_result, COUNT(*) FROM registration_history GROUP BY review_result")
        review_result_dist = cursor.fetchall()
        print("   review_result分布:")
        for row in review_result_dist:
            print(f"      {row[0]}: {row[1]} 个")
        
        # 5. 检查版本号顺序问题
        print("\n5. 检查版本号顺序问题：")
        cursor.execute('''
            SELECT 
                registration_number,
                COUNT(DISTINCT version_snapshot) as version_count
            FROM registration_history
            GROUP BY registration_number
            HAVING version_count > 1
            ORDER BY version_count DESC
            LIMIT 10
        ''')
        
        version_issues = cursor.fetchall()
        print("版本号数量大于1的登记号（显示前10条）：")
        for row in version_issues:
            print(f"   登记号: {row['registration_number']}, 版本数: {row['version_count']}")
        
        # 6. 检查具体登记号的版本历史
        print("\n6. 检查具体登记号的版本历史：")
        test_reg_num = 'Y20190004059'  # 使用之前看到的一个登记号
        cursor.execute('''
            SELECT 
                version_snapshot,
                review_result,
                change_type,
                recorded_at
            FROM registration_history
            WHERE registration_number = ?
            ORDER BY version_snapshot ASC
        ''', (test_reg_num,))
        
        history = cursor.fetchall()
        print(f"登记号 {test_reg_num} 的版本历史：")
        for record in history:
            version = record['version_snapshot']
            review_result = record['review_result']
            change_type = record['change_type']
            recorded_at = record['recorded_at']
            print(f"   版本 {version}: review_result={review_result}, change_type={change_type}, time={recorded_at}")
        
        # 7. 检查主表中的review_result情况
        print("\n7. 检查主表中的review_result情况：")
        cursor.execute("SELECT review_result, COUNT(*) FROM registrations GROUP BY review_result")
        main_review_result = cursor.fetchall()
        print("主表review_result分布:")
        for row in main_review_result:
            print(f"   {row[0]}: {row[1]} 个")
        
        print("\n=== 调试完成 ===")
        
    finally:
        conn.close()

if __name__ == "__main__":
    debug_transfer_a()
