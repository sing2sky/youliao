import sqlite3

# 连接数据库
conn = sqlite3.connect('pharma_supply_chain.db')
cursor = conn.cursor()

print('=== 数据库表列表 ===')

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
        
        # 显示每个表的前3条记录
        print(f'  前3条记录:')
        try:
            cursor.execute(f'SELECT * FROM {table[0]} LIMIT 3;')
            records = cursor.fetchall()
            for record in records:
                print(f'  - {record}')
        except Exception as e:
            print(f'  无法获取记录: {e}')
        print()
        
except Exception as e:
    print(f'查询表失败: {e}')

# 关闭连接
conn.close()
print('\n数据库检查完成')
