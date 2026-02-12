import sqlite3

# 重建数据库结构
def rebuild_database():
    """彻底重构数据库结构，实现全量版本追踪"""
    print("=== 重建数据库结构 (版本 2) ===")
    
    # 连接数据库
    conn = sqlite3.connect('data/youliao_main.db')
    cursor = conn.cursor()
    
    try:
        # 1. 彻底删除旧表，清理所有数据
        print("\n步骤 1: 删除旧表...")
        cursor.execute("DROP TABLE IF EXISTS registrations;")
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
                update_date DATE,           -- CDE 官网显示的更新日期 (业务时间)
                review_result TEXT,
                remarks TEXT,
                version INTEGER DEFAULT 1,  -- 核心：当前版本号
                first_seen_date DATE,       -- 首次捕获日期
                discovery_status TEXT DEFAULT 'Active'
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
                update_date DATE,           -- 发生变动时的业务时间
                review_result TEXT,
                remarks TEXT,
                -- 审计字段
                version_snapshot INTEGER,   -- 对应的版本号 (1, 2, 3...)
                change_type TEXT,           -- 'CREATED', 'UPDATED', 'MISSING'
                changed_fields TEXT,        -- 本次变动涉及哪些字段 (JSON 数组)
                recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP -- 系统录入时间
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
        print("新的双轨制结构已建立:")
        print("- 主表 registrations: 只存最新，用于快速查询")
        print("- 历史表 registration_history: 记录每一次变化的全貌")
        print("\n核心特性:")
        print("- 版本号作为排序依据")
        print("- 支持复合变更")
        print("- 全量版本追踪")
        
    except Exception as e:
        print(f"❌ 数据库重建失败: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    rebuild_database()
