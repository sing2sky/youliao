import sqlite3

# 连接真实的数据库
db_path = 'd:\\youliaotest\\data\\youliao_main.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print('=== 真实数据库结构检查 ===')
print(f'数据库路径: {db_path}')

# 列出所有表
try:
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print('\n数据库中的表:')
    for table in tables:
        print(f'- {table[0]}')
        
        # 显示每个表的结构
        print(f'  表结构:')
        cursor.execute(f'PRAGMA table_info({table[0]});')
        columns = cursor.fetchall()
        for col in columns:
            print(f'  - {col[1]} ({col[2]})')
        
        # 显示每个表的记录数
        cursor.execute(f'SELECT COUNT(*) FROM {table[0]};')
        count = cursor.fetchone()[0]
        print(f'  记录数: {count}')
        
        # 如果记录数较多，只显示前3条记录
        if count > 0:
            print(f'  前3条记录:')
            try:
                cursor.execute(f'SELECT * FROM {table[0]} LIMIT 3;')
                records = cursor.fetchall()
                for record in records:
                    # 限制输出长度
                    truncated_record = [str(item)[:50] for item in record]
                    print(f'  - {truncated_record}')
            except Exception as e:
                print(f'  无法获取记录: {e}')
        print()
        
except Exception as e:
    print(f'查询表失败: {e}')

# 尝试查询原料相关数据
try:
    print('\n=== 原料数据查询 ===')
    # 假设表名为registrations或类似名称
    for table_name in ['registrations', 'cde_api_basic_info', 'api_info']:
        try:
            cursor.execute(f'SELECT COUNT(*) FROM {table_name};')
            count = cursor.fetchone()[0]
            print(f'{table_name}表记录数: {count}')
            
            # 尝试查询一些原料名称
            cursor.execute(f'SELECT DISTINCT variety_name FROM {table_name} LIMIT 10;')
            apis = cursor.fetchall()
            print(f'前10个原料名称:')
            for api in apis:
                print(f'  - {api[0]}')
            break
        except Exception as e:
            print(f'查询{table_name}表失败: {e}')
            continue
            
except Exception as e:
    print(f'原料数据查询失败: {e}')

# 关闭连接
conn.close()
print('\n数据库检查完成')
