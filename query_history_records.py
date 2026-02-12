import sqlite3

# 查询历史记录
def query_history_records():
    """查询历史记录，验证存储格式"""
    print("=== 查询历史记录 ===")
    
    # 连接数据库
    conn = sqlite3.connect('data/youliao_main.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    try:
        # 查询最新的10条历史记录
        print("\n--- 最新10条历史记录 ---")
        cursor.execute('''
            SELECT history_id, registration_number, change_type, changed_fields, 
                   version_snapshot, recorded_at 
            FROM registration_history 
            ORDER BY history_id DESC 
            LIMIT 10
        ''')
        
        records = cursor.fetchall()
        print(f"共查询到 {len(records)} 条历史记录")
        
        for i, record in enumerate(records, 1):
            print(f"\n记录 {i}:")
            print(f"  历史ID: {record['history_id']}")
            print(f"  登记号: {record['registration_number']}")
            print(f"  变更类型: {record['change_type']}")
            print(f"  变更字段: {record['changed_fields']}")
            print(f"  版本快照: {record['version_snapshot']}")
            print(f"  记录时间: {record['recorded_at']}")
        
        # 查询不同变更类型的统计
        print("\n--- 变更类型统计 ---")
        cursor.execute('''
            SELECT change_type, COUNT(*) as count 
            FROM registration_history 
            GROUP BY change_type 
            ORDER BY count DESC
        ''')
        
        stats = cursor.fetchall()
        for stat in stats:
            print(f"  {stat['change_type']}: {stat['count']} 条")
        
        # 查询主表中的版本情况
        print("\n--- 主表版本统计 ---")
        cursor.execute('''
            SELECT version, COUNT(*) as count 
            FROM registrations 
            GROUP BY version 
            ORDER BY version DESC
        ''')
        
        versions = cursor.fetchall()
        for version in versions:
            print(f"  版本 {version['version']}: {version['count']} 条")
        
        # 查询缺失品种
        print("\n--- 缺失品种统计 ---")
        cursor.execute('''
            SELECT COUNT(*) as count 
            FROM registrations 
            WHERE discovery_status = 'Suspected_Missing'
        ''')
        
        missing_count = cursor.fetchone()['count']
        print(f"  疑似缺失品种: {missing_count} 个")
        
        print("\n✅ 查询完成")
        
    except Exception as e:
        print(f"❌ 查询失败: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    query_history_records()
