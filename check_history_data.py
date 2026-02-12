import sqlite3

# 数据库操作函数
def get_db_connection():
    """获取数据库连接"""
    conn = sqlite3.connect('data/youliao_main.db')
    conn.row_factory = sqlite3.Row
    return conn

# 查看历史记录数据
def check_history_data():
    """查看历史记录数据，了解时间戳格式"""
    print("=== 查看历史记录数据 ===")
    
    # 连接数据库
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 查看最新的10条历史记录
        print("\n--- 最新10条历史记录 ---")
        cursor.execute('''
            SELECT history_id, registration_number, change_type, recorded_at
            FROM registration_history 
            ORDER BY history_id DESC 
            LIMIT 10
        ''')
        
        records = cursor.fetchall()
        for i, record in enumerate(records, 1):
            print(f"记录 {i}:")
            print(f"  历史ID: {record['history_id']}")
            print(f"  登记号: {record['registration_number']}")
            print(f"  变更类型: {record['change_type']}")
            print(f"  记录时间: {record['recorded_at']}")
            print(f"  时间类型: {type(record['recorded_at'])}")
        
        # 查看2025年的记录
        print("\n--- 尝试查找2025年的记录 ---")
        cursor.execute('''
            SELECT COUNT(*) as count 
            FROM registration_history 
            WHERE recorded_at LIKE '2025%'
        ''')
        count_2025 = cursor.fetchone()['count']
        print(f"包含'2025'的记录数: {count_2025}")
        
        # 查看记录时间的格式
        print("\n--- 查看记录时间格式 ---")
        cursor.execute('''
            SELECT DISTINCT SUBSTR(recorded_at, 1, 10) as date_part
            FROM registration_history 
            ORDER BY date_part DESC 
            LIMIT 20
        ''')
        date_parts = cursor.fetchall()
        print("最近20个不同的日期:")
        for i, row in enumerate(date_parts, 1):
            print(f"  {i}. {row['date_part']}")
        
        # 查看主表中的first_seen_date
        print("\n--- 查看主表中的first_seen_date ---")
        cursor.execute('''
            SELECT COUNT(*) as count 
            FROM registrations 
            WHERE first_seen_date LIKE '2025%'
        ''')
        count_2025_first = cursor.fetchone()['count']
        print(f"2025年首次入库的记录数: {count_2025_first}")
        
    except Exception as e:
        print(f"查询失败: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    check_history_data()
