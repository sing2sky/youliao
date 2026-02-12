import sqlite3

# 重建数据库结构
def rebuild_database():
    """清理旧表并建立新的双轨制数据库结构"""
    print("=== 重建数据库结构 ===")
    
    # 连接数据库
    conn = sqlite3.connect('data/youliao_main.db')
    cursor = conn.cursor()
    
    try:
        # 1. 彻底删除旧表，清理所有测试数据
        print("步骤 1: 删除旧表...")
        cursor.execute("DROP TABLE IF EXISTS registrations;")
        cursor.execute("DROP TABLE IF EXISTS status_audit_logs;")
        cursor.execute("DROP TABLE IF EXISTS registration_history;")
        conn.commit()
        print("旧表删除完成")
        
        # 2. 创建新的主表：registrations
        print("\n步骤 2: 创建主表 registrations...")
        cursor.execute('''
            CREATE TABLE registrations (
                registration_number TEXT PRIMARY KEY,
                variety_name TEXT,
                company_name TEXT,
                company_address TEXT,
                product_source TEXT,
                package_specification TEXT,
                strength_specification TEXT,
                update_date DATE,
                review_result TEXT,
                remarks TEXT,
                -- 审计元数据
                version INTEGER DEFAULT 1,         -- 当前版本号
                first_seen_date DATE,              -- 首次入库日期
                last_seen_date DATE,               -- 最后同步日期
                discovery_status TEXT DEFAULT 'Active' -- 当前活跃状态
            );
        ''')
        conn.commit()
        print("主表创建完成")
        
        # 3. 创建新的历史表：registration_history
        print("\n步骤 3: 创建历史表 registration_history...")
        cursor.execute('''
            CREATE TABLE registration_history (
                history_id INTEGER PRIMARY KEY AUTOINCREMENT,
                registration_number TEXT,
                variety_name TEXT,
                company_name TEXT,
                company_address TEXT,
                product_source TEXT,
                package_specification TEXT,
                strength_specification TEXT,
                update_date DATE,
                review_result TEXT,
                remarks TEXT,
                -- 变动描述
                change_type TEXT,        -- 'CREATED' (新增), 'UPDATED' (变更), 'MISSING' (缺失)
                changed_fields TEXT,     -- 记录本次变动的字段名 (JSON 数组)
                version_snapshot INTEGER, -- 对应的版本号
                recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        ''')
        conn.commit()
        print("历史表创建完成")
        
        # 4. 验证表结构
        print("\n步骤 4: 验证表结构...")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print("当前数据库表:")
        for table in tables:
            print(f"  - {table[0]}")
        
        # 验证主表结构
        print("\n主表 registrations 结构:")
        cursor.execute("PRAGMA table_info(registrations);")
        main_table_info = cursor.fetchall()
        for column in main_table_info:
            print(f"  {column[1]} ({column[2]})")
        
        # 验证历史表结构
        print("\n历史表 registration_history 结构:")
        cursor.execute("PRAGMA table_info(registration_history);")
        history_table_info = cursor.fetchall()
        for column in history_table_info:
            print(f"  {column[1]} ({column[2]})")
        
        print("\n✅ 数据库结构重建完成！")
        print("双轨制结构已建立:")
        print("- 主表 registrations: 存储每个文号的最新面貌")
        print("- 历史表 registration_history: 存储每一帧的全量快照")
        
    except Exception as e:
        print(f"❌ 数据库重建失败: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    rebuild_database()
