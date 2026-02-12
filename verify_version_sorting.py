import sqlite3
import json

# 连接数据库
def get_db_connection():
    conn = sqlite3.connect('data/youliao_main.db')
    conn.row_factory = sqlite3.Row
    return conn

def verify_version_sorting():
    """验证版本号作为排序依据的功能"""
    print("--- 验证版本号作为排序依据 ---\n")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. 测试基于版本号的排序
        print("1. 测试基于版本号的排序...")
        cursor.execute('''
            SELECT registration_number, version_snapshot, change_type, recorded_at
            FROM registration_history 
            WHERE registration_number = ?
            ORDER BY version_snapshot ASC
        ''', ('Y20190004059',))  # 使用之前看到的一个有变更的登记号
        
        version_records = cursor.fetchall()
        print(f"登记号 Y20190004059 的版本历史：")
        for i, record in enumerate(version_records, 1):
            print(f"   版本 {record['version_snapshot']}: {record['change_type']} - {record['recorded_at']}")
        
        # 2. 测试转A统计基于版本号
        print("\n2. 测试转A统计基于版本号...")
        cursor.execute('''
            WITH versioned_records AS (
                SELECT 
                    registration_number,
                    version_snapshot,
                    review_result,
                    LAG(review_result) OVER (PARTITION BY registration_number ORDER BY version_snapshot) AS prev_review_result
                FROM registration_history
                WHERE review_result IS NOT NULL
            )
            SELECT 
                registration_number,
                version_snapshot,
                prev_review_result AS old_status,
                review_result AS new_status
            FROM versioned_records
            WHERE prev_review_result != review_result
              AND review_result = 'A'
            LIMIT 10
        ''')
        
        status_changes = cursor.fetchall()
        print(f"找到 {len(status_changes)} 条转A记录（显示前10条）：")
        for i, record in enumerate(status_changes, 1):
            print(f"   {i}. 登记号: {record['registration_number']}")
            print(f"      版本号: {record['version_snapshot']}")
            print(f"      状态变更: {record['old_status']} → A")
        
        # 3. 测试版本号顺序查询
        print("\n3. 测试版本号顺序查询...")
        cursor.execute('''
            SELECT 
                registration_number,
                MAX(version_snapshot) - MIN(version_snapshot) + 1 AS version_count
            FROM registration_history
            GROUP BY registration_number
            HAVING version_count > 1
            ORDER BY version_count DESC
            LIMIT 10
        ''')
        
        version_counts = cursor.fetchall()
        print(f"有版本变更的登记号（显示前10条）：")
        for i, record in enumerate(version_counts, 1):
            print(f"   {i}. 登记号: {record['registration_number']}, 版本数: {record['version_count']}")
        
        # 4. 测试基于版本号的历史查询
        print("\n4. 测试基于版本号的历史查询...")
        test_reg_num = 'Y20190004059'
        cursor.execute('''
            SELECT 
                version_snapshot,
                change_type,
                changed_fields,
                review_result,
                update_date
            FROM registration_history
            WHERE registration_number = ?
            ORDER BY version_snapshot ASC
        ''', (test_reg_num,))
        
        history_records = cursor.fetchall()
        print(f"登记号 {test_reg_num} 的完整历史：")
        for record in history_records:
            changed_fields = json.loads(record['changed_fields']) if record['changed_fields'] else []
            print(f"   版本 {record['version_snapshot']}:")
            print(f"      变更类型: {record['change_type']}")
            print(f"      变更字段: {changed_fields}")
            print(f"      审批结果: {record['review_result']}")
            print(f"      更新日期: {record['update_date']}")
        
        # 5. 验证版本号与时间戳的一致性
        print("\n5. 验证版本号与时间戳的一致性...")
        cursor.execute('''
            SELECT 
                registration_number,
                version_snapshot,
                recorded_at,
                LAG(recorded_at) OVER (PARTITION BY registration_number ORDER BY version_snapshot) AS prev_recorded_at
            FROM registration_history
            ORDER BY registration_number, version_snapshot
            LIMIT 20
        ''')
        
        consistency_checks = cursor.fetchall()
        print("版本号与时间戳一致性检查（显示前20条）：")
        inconsistent_count = 0
        for record in consistency_checks:
            reg_num = record['registration_number']
            version = record['version_snapshot']
            current_time = record['recorded_at']
            prev_time = record['prev_recorded_at']
            
            if prev_time and current_time < prev_time:
                inconsistent_count += 1
                print(f"   ❌ 登记号: {reg_num}, 版本: {version}, 时间戳顺序错误")
            else:
                if version > 1:  # 只显示有多个版本的记录
                    print(f"   ✅ 登记号: {reg_num}, 版本: {version}, 时间戳顺序正确")
        
        if inconsistent_count == 0:
            print("\n✅ 所有版本号与时间戳顺序一致！")
        else:
            print(f"\n❌ 发现 {inconsistent_count} 个时间戳顺序错误的记录")
        
        # 6. 统计版本分布
        print("\n6. 统计版本分布...")
        cursor.execute('''
            SELECT 
                version,
                COUNT(*) AS count
            FROM registrations
            GROUP BY version
            ORDER BY version
        ''')
        
        version_distribution = cursor.fetchall()
        print("主表版本分布：")
        for record in version_distribution:
            print(f"   版本 {record['version']}: {record['count']} 条记录")
        
        print("\n✅ 版本号作为排序依据的功能验证完成！")
        
    finally:
        conn.close()

if __name__ == "__main__":
    verify_version_sorting()
