import sqlite3

# 连接到数据库
conn = sqlite3.connect('data/youliao_main.db')
cursor = conn.cursor()

print("=== 数据库审查报告 ===")
print()

# 1. 查看所有表
print("1. 数据库表:")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
for table in tables:
    print(f"   - {table[0]}")
print()

# 2. 查看每个表的结构
for table in tables:
    table_name = table[0]
    print(f"2. {table_name} 表结构:")
    cursor.execute(f"PRAGMA table_info({table_name});")
    columns = cursor.fetchall()
    print("   字段名\t数据类型\t是否主键\t默认值")
    print("   " + "-" * 60)
    for col in columns:
        col_id, name, dtype, not_null, default, pk = col
        pk_str = "是" if pk else "否"
        default_str = default if default else "None"
        print(f"   {name}\t{dtype}\t{pk_str}\t{default_str}")
    print()

# 3. 查看每个表的记录数
for table in tables:
    table_name = table[0]
    cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
    count = cursor.fetchone()[0]
    print(f"3. {table_name} 表记录数: {count}")
print()

# 4. 查看 registrations 表的前 10 条记录
print("4. registrations 表前 10 条记录:")
cursor.execute("SELECT * FROM registrations LIMIT 10;")
records = cursor.fetchall()
# 获取列名
cursor.execute("PRAGMA table_info(registrations);")
columns = [col[1] for col in cursor.fetchall()]
print("   " + "\t".join(columns))
print("   " + "-" * 120)
for record in records:
    print("   " + "\t".join(str(field) for field in record))
print()

# 5. 查看 registration_history 表的前 10 条记录
print("5. registration_history 表前 10 条记录:")
cursor.execute("SELECT * FROM registration_history LIMIT 10;")
records = cursor.fetchall()
# 获取列名
cursor.execute("PRAGMA table_info(registration_history);")
columns = [col[1] for col in cursor.fetchall()]
print("   " + "\t".join(columns))
print("   " + "-" * 120)
for record in records:
    print("   " + "\t".join(str(field) for field in record))
print()

# 6. 分析数据分布
print("6. 数据分布分析:")

# 状态分布
print("   6.1 状态分布:")
cursor.execute("SELECT review_result, COUNT(*) as count FROM registrations GROUP BY review_result;")
status_dist = cursor.fetchall()
for status, count in status_dist:
    print(f"      {status}: {count}")
print()

# 品种分布（前 10 个）
print("   6.2 品种分布（前 10 个）:")
cursor.execute("SELECT variety_name, COUNT(*) as count FROM registrations GROUP BY variety_name ORDER BY count DESC LIMIT 10;")
variety_dist = cursor.fetchall()
for variety, count in variety_dist:
    print(f"      {variety}: {count}")
print()

# 厂家分布（前 10 个）
print("   6.3 厂家分布（前 10 个）:")
cursor.execute("SELECT company_name, COUNT(*) as count FROM registrations GROUP BY company_name ORDER BY count DESC LIMIT 10;")
company_dist = cursor.fetchall()
for company, count in company_dist:
    print(f"      {company}: {count}")
print()

# 7. 检查历史版本数据
print("7. 历史版本数据检查:")
cursor.execute("SELECT COUNT(*) FROM registration_history WHERE review_result = 'I' AND EXISTS (SELECT 1 FROM registration_history rh2 WHERE rh2.variety_name = registration_history.variety_name AND rh2.company_name = registration_history.company_name AND rh2.review_result = 'A' AND rh2.version > registration_history.version);")
transfer_a_count = cursor.fetchone()[0]
print(f"   从 I 转为 A 的记录数: {transfer_a_count}")
print()

# 关闭连接
conn.close()
print("=== 数据库审查完成 ===")
