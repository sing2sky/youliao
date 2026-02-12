import sqlite3

# 数据库操作函数
def get_db_connection():
    """获取数据库连接"""
    conn = sqlite3.connect('data/youliao_main.db')
    conn.row_factory = sqlite3.Row
    return conn

# 检查review_result分布
def check_review_result_distribution():
    """检查review_result的分布情况"""
    print("=== 检查review_result分布 ===")
    
    # 连接数据库
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. 检查主表中review_result的分布
        print("\n--- 主表review_result分布 ---")
        cursor.execute('''
            SELECT review_result, COUNT(*) as count 
            FROM registrations 
            GROUP BY review_result
            ORDER BY count DESC
        ''')
        
        main_distribution = cursor.fetchall()
        for row in main_distribution:
            print(f"  {row['review_result']}: {row['count']}")
        
        # 2. 检查历史表中包含review_result变更的记录
        print("\n--- 历史表中review_result变更记录 ---")
        cursor.execute('''
            SELECT COUNT(*) as count 
            FROM registration_history 
            WHERE change_type = 'UPDATED'
            AND changed_fields LIKE '%review_result%'
        ''')
        
        review_result_changes = cursor.fetchone()['count']
        print(f"  包含review_result变更的记录数: {review_result_changes}")
        
        # 3. 检查历史表中review_result为A的记录
        print("\n--- 历史表中review_result为A的记录 ---")
        cursor.execute('''
            SELECT COUNT(*) as count 
            FROM registration_history 
            WHERE review_result = 'A'
        ''')
        
        a_records = cursor.fetchone()['count']
        print(f"  review_result为A的记录数: {a_records}")
        
        # 4. 检查历史表中review_result为I的记录
        print("\n--- 历史表中review_result为I的记录 ---")
        cursor.execute('''
            SELECT COUNT(*) as count 
            FROM registration_history 
            WHERE review_result = 'I'
        ''')
        
        i_records = cursor.fetchone()['count']
        print(f"  review_result为I的记录数: {i_records}")
        
        # 5. 检查2025年导入的记录中review_result为A的情况
        print("\n--- 2025年导入记录中review_result为A的情况 ---")
        cursor.execute('''
            SELECT rh.review_result, COUNT(*) as count 
            FROM registration_history rh
            JOIN registrations r ON rh.registration_number = r.registration_number
            WHERE r.first_seen_date >= '2025-01-01' AND r.first_seen_date <= '2025-12-31'
            GROUP BY rh.review_result
            ORDER BY count DESC
        ''')
        
        yearly_distribution = cursor.fetchall()
        for row in yearly_distribution:
            print(f"  {row['review_result']}: {row['count']}")
        
        # 6. 检查历史表中review_result从非A变为A的记录
        print("\n--- 检查review_result从非A变为A的记录 ---")
        # 这里需要通过历史记录的顺序来判断状态变化
        # 我们可以通过查看每个登记号的历史记录，找到第一次变为A的记录
        cursor.execute('''
            SELECT rh1.registration_number, rh1.review_result, rh1.recorded_at
            FROM registration_history rh1
            WHERE rh1.review_result = 'A'
            AND NOT EXISTS (
                SELECT 1 FROM registration_history rh2
                WHERE rh2.registration_number = rh1.registration_number
                AND rh2.review_result = 'A'
                AND rh2.history_id < rh1.history_id
            )
            LIMIT 10
        ''')
        
        first_a_records = cursor.fetchall()
        print(f"  首次变为A的记录数: {len(first_a_records)}")
        print("  前10条记录:")
        for i, record in enumerate(first_a_records[:10], 1):
            print(f"  {i}. 登记号: {record['registration_number']}, 状态: {record['review_result']}, 时间: {record['recorded_at']}")
        
    except Exception as e:
        print(f"检查过程失败: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    check_review_result_distribution()
