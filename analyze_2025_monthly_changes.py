import sqlite3
import json
from datetime import datetime

# 连接数据库
def get_db_connection():
    conn = sqlite3.connect('data/youliao_main.db')
    conn.row_factory = sqlite3.Row
    return conn

def analyze_2025_monthly_changes():
    """分析2025年月度变化数量"""
    print("=== 2025年月度变化数量统计 ===\n")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. 定义2025年月份列表
        months = [
            '2025-01', '2025-02', '2025-03', '2025-04', 
            '2025-05', '2025-06', '2025-07', '2025-08', 
            '2025-09', '2025-10', '2025-11', '2025-12'
        ]
        
        # 2. 统计每月新增品种
        print("1. 每月新增品种统计：")
        cursor.execute('''
            SELECT 
                strftime('%Y-%m', first_seen_date) as month,
                COUNT(*) as new_count
            FROM registrations
            WHERE first_seen_date >= '2025-01-01' AND first_seen_date <= '2025-12-31'
            GROUP BY month
            ORDER BY month
        ''')
        
        new_stats = {row['month']: row['new_count'] for row in cursor.fetchall()}
        for month in months:
            count = new_stats.get(month, 0)
            print(f"   {month}: {count} 个")
        
        # 3. 统计每月缺失品种
        print("\n2. 每月缺失品种统计：")
        cursor.execute('''
            SELECT 
                strftime('%Y-%m', recorded_at) as month,
                COUNT(*) as missing_count
            FROM registration_history
            WHERE change_type = 'MISSING'
              AND recorded_at >= '2025-01-01' AND recorded_at <= '2025-12-31'
            GROUP BY month
            ORDER BY month
        ''')
        
        missing_stats = {row['month']: row['missing_count'] for row in cursor.fetchall()}
        for month in months:
            count = missing_stats.get(month, 0)
            print(f"   {month}: {count} 个")
        
        # 4. 统计每月转A品种
        print("\n3. 每月转A品种统计：")
        cursor.execute('''
            WITH versioned_records AS (
                SELECT 
                    registration_number,
                    version_snapshot,
                    review_result,
                    LAG(review_result) OVER (PARTITION BY registration_number ORDER BY version_snapshot) AS prev_review_result,
                    strftime('%Y-%m', recorded_at) as month
                FROM registration_history
                WHERE recorded_at >= '2025-01-01' AND recorded_at <= '2025-12-31'
                  AND review_result IS NOT NULL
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
        
        transfer_a_stats = {row['month']: row['transfer_count'] for row in cursor.fetchall()}
        for month in months:
            count = transfer_a_stats.get(month, 0)
            print(f"   {month}: {count} 个")
        
        # 5. 统计每月转I品种
        print("\n4. 每月转I品种统计：")
        cursor.execute('''
            WITH versioned_records AS (
                SELECT 
                    registration_number,
                    version_snapshot,
                    review_result,
                    LAG(review_result) OVER (PARTITION BY registration_number ORDER BY version_snapshot) AS prev_review_result,
                    strftime('%Y-%m', recorded_at) as month
                FROM registration_history
                WHERE recorded_at >= '2025-01-01' AND recorded_at <= '2025-12-31'
                  AND review_result IS NOT NULL
            )
            SELECT 
                month,
                COUNT(*) as transfer_count
            FROM versioned_records
            WHERE prev_review_result != review_result
              AND review_result = 'I'
            GROUP BY month
            ORDER BY month
        ''')
        
        transfer_i_stats = {row['month']: row['transfer_count'] for row in cursor.fetchall()}
        for month in months:
            count = transfer_i_stats.get(month, 0)
            print(f"   {month}: {count} 个")
        
        # 6. 综合统计
        print("\n5. 综合统计：")
        print("\n月份       新增    缺失    转A    转I")
        print("-" * 40)
        
        total_new = 0
        total_missing = 0
        total_transfer_a = 0
        total_transfer_i = 0
        
        for month in months:
            new = new_stats.get(month, 0)
            missing = missing_stats.get(month, 0)
            transfer_a = transfer_a_stats.get(month, 0)
            transfer_i = transfer_i_stats.get(month, 0)
            
            total_new += new
            total_missing += missing
            total_transfer_a += transfer_a
            total_transfer_i += transfer_i
            
            print(f"{month}    {new:4}    {missing:4}    {transfer_a:4}    {transfer_i:4}")
        
        print("-" * 40)
        print(f"总计       {total_new:4}    {total_missing:4}    {total_transfer_a:4}    {total_transfer_i:4}")
        
        # 7. 版本号统计
        print("\n6. 版本号统计：")
        cursor.execute('''
            SELECT 
                version,
                COUNT(*) as count
            FROM registrations
            GROUP BY version
            ORDER BY version
        ''')
        
        version_stats = cursor.fetchall()
        for row in version_stats:
            print(f"   版本 {row['version']}: {row['count']} 个记录")
        
        # 8. 历史记录统计
        print("\n7. 历史记录统计：")
        cursor.execute('''
            SELECT 
                change_type,
                COUNT(*) as count
            FROM registration_history
            WHERE strftime('%Y', recorded_at) = '2025'
            GROUP BY change_type
        ''')
        
        history_stats = cursor.fetchall()
        for row in history_stats:
            print(f"   {row['change_type']}: {row['count']} 条记录")
        
        print("\n=== 统计完成 ===")
        
    finally:
        conn.close()

if __name__ == "__main__":
    analyze_2025_monthly_changes()
