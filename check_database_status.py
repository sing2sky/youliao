import sqlite3
import os

# 检查文件大小
db_path = 'data/youliao_main.db'
db_size = os.path.getsize(db_path)
print(f"数据库文件大小: {db_size} 字节 ({db_size / 1024:.2f} KB)")
print()

# 连接到数据库
try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    print("成功连接到数据库")
    print()
    
    # 检查完整性
    print("1. 数据库完整性检查:")
    cursor.execute("PRAGMA integrity_check;")
    integrity_result = cursor.fetchone()[0]
    print(f"   结果: {integrity_result}")
    print()
    
    # 检查表结构
    print("2. 表结构检查:")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    for table in tables:
        table_name = table[0]
        print(f"   表: {table_name}")
        # 检查字段
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        print(f"      字段数: {len(columns)}")
        # 检查记录数
        cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
        count = cursor.fetchone()[0]
        print(f"      记录数: {count}")
    print()
    
    # 检查索引
    print("3. 索引检查:")
    cursor.execute("SELECT name FROM sqlite_master WHERE type='index';")
    indexes = cursor.fetchall()
    print(f"   索引数: {len(indexes)}")
    for idx in indexes:
        print(f"   - {idx[0]}")
    print()
    
    # 检查前几条记录
    print("4. 数据样本检查:")
    for table in tables:
        table_name = table[0]
        if table_name != 'sqlite_sequence':
            print(f"   表: {table_name}")
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3;")
            records = cursor.fetchall()
            if records:
                print(f"      前 3 条记录:")
                for record in records:
                    print(f"      {record[:3]}...")  # 只显示前3个字段
            else:
                print(f"      无记录")
    print()
    
    # 关闭连接
    conn.close()
    print("数据库检查完成")
    
    # 分析结果
    print()
    print("=== 分析结果 ===")
    if db_size < 1024 * 1024:  # 小于1MB
        print("⚠️  警告: 数据库文件大小异常，可能被截断或损坏")
    if integrity_result != 'ok':
        print("⚠️  警告: 数据库完整性检查失败")
    
    # 检查记录数
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM registrations;")
    reg_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM registration_history;")
    hist_count = cursor.fetchone()[0]
    conn.close()
    
    if reg_count < 1000:
        print("⚠️  警告: registrations 表记录数异常偏少")
    if hist_count < 10000:
        print("⚠️  警告: registration_history 表记录数异常偏少")
    
    print()
    print("=== 建议操作 ===")
    if db_size < 1024 * 1024 or reg_count < 1000 or hist_count < 10000:
        print("1. 检查是否有最近的数据库备份")
        print("2. 尝试从备份恢复数据库")
        print("3. 检查应用程序是否有异常的数据库操作")
    else:
        print("数据库状态正常")
        
except Exception as e:
    print(f"数据库检查失败: {e}")
