import sqlite3
import datetime

# 连接数据库
db_path = 'data/youliao_main.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== 数据库检查报告 ===")

# 1. 查看表结构
print("\n1. 数据库表结构:")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
for table in tables:
    print(f"- {table[0]}")

# 2. 查看 registration_history 表结构
print("\n2. registration_history 表结构:")
cursor.execute("PRAGMA table_info(registration_history);")
columns = cursor.fetchall()
for col in columns:
    print(f"- {col[1]}: {col[2]}")

# 3. 统计 2 月 1 日之后的记录数量
print("\n3. 2月1日之后的记录数量:")
cursor.execute("SELECT COUNT(*) FROM registration_history WHERE recorded_at >= '2026-02-01';")
count = cursor.fetchone()[0]
print(f"记录数量: {count}")

# 4. 检查版本号的分布情况
print("\n4. 版本号分布情况:")
cursor.execute("SELECT MIN(version_snapshot), MAX(version_snapshot) FROM registration_history WHERE recorded_at >= '2026-02-01';")
min_max = cursor.fetchone()
print(f"最小版本: {min_max[0]}, 最大版本: {min_max[1]}")

# 5. 检查转 A 记录的情况
print("\n5. 转 A 记录情况:")
cursor.execute("SELECT COUNT(*) FROM registration_history WHERE recorded_at >= '2026-02-01' AND change_type = 'UPDATED' AND review_result = 'A';")
transfer_a_count = cursor.fetchone()[0]
print(f"转 A 记录数量: {transfer_a_count}")

# 6. 检查转 A 统计的子查询结果数量
print("\n6. 转 A 统计子查询结果数量:")
subquery = """
SELECT COUNT(*) FROM (
    SELECT registration_number
    FROM registration_history
    WHERE recorded_at BETWEEN '2026-02-01' AND '2026-02-28'
    AND change_type = 'UPDATED'
    GROUP BY registration_number
    HAVING 
        MAX(CASE WHEN review_result = 'A' THEN version_snapshot ELSE 0 END) >
        MAX(CASE WHEN review_result != 'A' THEN version_snapshot ELSE 0 END)
)
"""
cursor.execute(subquery)
stat_count = cursor.fetchone()[0]
print(f"转 A 统计数量: {stat_count}")

# 7. 检查前 10 条转 A 记录的详细信息
print("\n7. 前 10 条转 A 记录:")
cursor.execute("""
SELECT registration_number, recorded_at, version_snapshot, review_result, change_type
FROM registration_history
WHERE recorded_at >= '2026-02-01' AND change_type = 'UPDATED' AND review_result = 'A'
ORDER BY recorded_at DESC
LIMIT 10
""")
records = cursor.fetchall()
for i, record in enumerate(records, 1):
    print(f"{i}. 登记号: {record[0]}, 记录时间: {record[1]}, 版本: {record[2]}, 审批结果: {record[3]}, 变更类型: {record[4]}")

# 8. 检查 registrations 表中的数据情况
print("\n8. registrations 表数据情况:")
cursor.execute("SELECT COUNT(*) FROM registrations;")
reg_count = cursor.fetchone()[0]
print(f"总记录数: {reg_count}")

cursor.execute("SELECT COUNT(*) FROM registrations WHERE first_seen_date >= '2026-02-01';")
new_reg_count = cursor.fetchone()[0]
print(f"2月1日之后新增记录数: {new_reg_count}")

# 关闭连接
conn.close()

print("\n=== 检查完成 ===")
