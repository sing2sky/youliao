import sqlite3
import json

# 连接数据库
def get_db_connection():
    conn = sqlite3.connect('data/youliao_main.db')
    conn.row_factory = sqlite3.Row
    return conn

def verify_complex_changes():
    """验证复合变更处理是否正确"""
    print("--- 验证复合变更处理 ---\n")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. 查询更新记录
        print("1. 查询更新记录...")
        cursor.execute('''
            SELECT registration_number, version_snapshot, change_type, changed_fields, recorded_at
            FROM registration_history 
            WHERE change_type = 'UPDATED' 
            ORDER BY recorded_at DESC 
            LIMIT 10
        ''')
        
        updated_records = cursor.fetchall()
        print(f"找到 {len(updated_records)} 条更新记录（显示前10条）：\n")
        
        for i, record in enumerate(updated_records, 1):
            reg_num = record['registration_number']
            version = record['version_snapshot']
            changed_fields = json.loads(record['changed_fields'])
            
            print(f"{i}. 登记号: {reg_num}")
            print(f"   版本号: {version}")
            print(f"   变更字段: {changed_fields}")
            print(f"   变更时间: {record['recorded_at']}")
            print()
        
        # 2. 验证每个更新操作只产生一条历史记录
        print("2. 验证每个更新操作只产生一条历史记录...")
        cursor.execute('''
            SELECT registration_number, COUNT(*) as count
            FROM registration_history 
            WHERE change_type = 'UPDATED' 
            GROUP BY registration_number, version_snapshot
            HAVING COUNT(*) > 1
        ''')
        
        duplicate_records = cursor.fetchall()
        if duplicate_records:
            print(f"❌ 发现 {len(duplicate_records)} 个重复的更新记录：")
            for record in duplicate_records:
                print(f"   登记号: {record['registration_number']}, 重复次数: {record['count']}")
        else:
            print("✅ 所有更新操作都只产生了一条历史记录，复合变更处理正确！")
        
        # 3. 验证版本号递增
        print("\n3. 验证版本号递增...")
        cursor.execute('''
            SELECT registration_number, version
            FROM registrations
            ORDER BY version DESC
            LIMIT 10
        ''')
        
        latest_versions = cursor.fetchall()
        print("最新版本号（显示前10条）：")
        for record in latest_versions:
            print(f"   登记号: {record['registration_number']}, 当前版本: {record['version']}")
        
        # 4. 验证主表和历史表的版本对应关系
        print("\n4. 验证主表和历史表的版本对应关系...")
        cursor.execute('''
            SELECT r.registration_number, r.version as main_version, 
                   MAX(h.version_snapshot) as latest_history_version
            FROM registrations r
            JOIN registration_history h ON r.registration_number = h.registration_number
            GROUP BY r.registration_number
            ORDER BY ABS(r.version - MAX(h.version_snapshot)) DESC
            LIMIT 10
        ''')
        
        version_mismatches = cursor.fetchall()
        print("版本对应关系（显示前10条）：")
        for record in version_mismatches:
            reg_num = record['registration_number']
            main_version = record['main_version']
            history_version = record['latest_history_version']
            match = "✅" if main_version == history_version else "❌"
            print(f"   {match} 登记号: {reg_num}, 主表版本: {main_version}, 历史表最新版本: {history_version}")
        
        # 5. 统计总体情况
        print("\n5. 统计总体情况...")
        cursor.execute("SELECT COUNT(*) FROM registrations")
        total_registrations = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM registration_history")
        total_history = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM registration_history WHERE change_type = 'CREATED'")
        created_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM registration_history WHERE change_type = 'UPDATED'")
        updated_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM registration_history WHERE change_type = 'MISSING'")
        missing_count = cursor.fetchone()[0]
        
        print(f"总登记号数: {total_registrations}")
        print(f"总历史记录数: {total_history}")
        print(f"创建记录数: {created_count}")
        print(f"更新记录数: {updated_count}")
        print(f"缺失记录数: {missing_count}")
        
        print("\n✅ 复合变更处理验证完成！")
        
    finally:
        conn.close()

if __name__ == "__main__":
    verify_complex_changes()
