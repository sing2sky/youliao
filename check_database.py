import sqlite3

# 连接数据库
conn = sqlite3.connect('pharma_supply_chain.db')
cursor = conn.cursor()

print('=== 数据库结构检查 ===')

# 检查表结构
try:
    cursor.execute('PRAGMA table_info(registrations)')
    print('\nregistrations表结构:')
    for row in cursor.fetchall():
        print(row)
except Exception as e:
    print(f'检查registrations表失败: {e}')

# 检查总记录数
try:
    cursor.execute('SELECT COUNT(*) FROM registrations')
    total_records = cursor.fetchone()[0]
    print(f'\n总记录数: {total_records}')
except Exception as e:
    print(f'查询总记录数失败: {e}')

# 获取前5条记录
try:
    cursor.execute('SELECT variety_name, company_name, update_date FROM registrations LIMIT 5')
    print('\n前5条记录:')
    for row in cursor.fetchall():
        print(row)
except Exception as e:
    print(f'查询前5条记录失败: {e}')

# 采样查询20个不同的原料药
try:
    print('\n=== 采样查询20个原料药 ===')
    cursor.execute('''
        SELECT DISTINCT variety_name 
        FROM registrations 
        ORDER BY RANDOM() 
        LIMIT 20
    ''')
    sampled_apis = cursor.fetchall()
    
    print(f'\n采样到 {len(sampled_apis)} 个原料药:')
    for api in sampled_apis:
        print(api[0])
    
    # 为每个采样的原料药获取备案时间和药厂信息
    print('\n=== 详细备案信息 ===')
    for i, (api_name,) in enumerate(sampled_apis[:5]):  # 只显示前5个，避免输出过多
        print(f'\n{i+1}. 原料药: {api_name}')
        cursor.execute('''
            SELECT company_name, update_date 
            FROM registrations 
            WHERE variety_name = ? 
            ORDER BY update_date DESC 
            LIMIT 3
        ''', (api_name,))
        records = cursor.fetchall()
        if records:
            for company, date in records:
                print(f'   - 药厂: {company}, 备案时间: {date}')
        else:
            print('   - 无备案信息')
            
except Exception as e:
    print(f'采样查询失败: {e}')

# 关闭连接
conn.close()
print('\n数据库检查完成')
