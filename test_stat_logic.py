import sqlite3
import datetime

# 连接数据库
db_path = 'data/youliao_main.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== 统计逻辑测试报告 ===")

# 测试时间范围
start_date = '2026-02-01'
end_date = '2026-02-28'

print(f"\n测试时间范围: {start_date} 到 {end_date}")

# 1. 测试修改前的转A统计逻辑
print("\n1. 修改前的转A统计逻辑:")
original_query = """
SELECT COUNT(*) FROM (
    SELECT registration_number
    FROM registration_history
    WHERE recorded_at BETWEEN ? AND ?
    AND change_type = 'UPDATED'
    GROUP BY registration_number
    HAVING 
        MAX(CASE WHEN review_result = 'A' THEN version_snapshot ELSE 0 END) >
        MAX(CASE WHEN review_result != 'A' THEN version_snapshot ELSE 0 END)
)
"""
cursor.execute(original_query, (start_date, end_date))
original_count = cursor.fetchone()[0]
print(f"修改前转A统计数量: {original_count}")

# 2. 测试修改后的转A统计逻辑
print("\n2. 修改后的转A统计逻辑:")
modified_query = """
SELECT COUNT(*) FROM (
    SELECT registration_number
    FROM registration_history
    WHERE recorded_at BETWEEN ? AND ?
    AND change_type = 'UPDATED'
    GROUP BY registration_number
    HAVING 
        MAX(CASE WHEN review_result = 'A' THEN version_snapshot ELSE 0 END) >
        MAX(CASE WHEN review_result != 'A' THEN version_snapshot ELSE 0 END)
    AND
        -- 确保该品种在本月之前没有A状态的记录
        NOT EXISTS (
            SELECT 1 FROM registration_history rh2
            WHERE rh2.registration_number = registration_history.registration_number
            AND rh2.review_result = 'A'
            AND rh2.recorded_at < ?
        )
)
"""
cursor.execute(modified_query, (start_date, end_date, start_date))
modified_count = cursor.fetchone()[0]
print(f"修改后转A统计数量: {modified_count}")

# 3. 测试修改前的消失品种统计逻辑
print("\n3. 修改前的消失品种统计逻辑:")
original_disappeared_query = """
SELECT COUNT(*) FROM registration_history 
WHERE recorded_at BETWEEN ? AND ?
AND change_type = 'MISSING'
"""
cursor.execute(original_disappeared_query, (start_date, end_date))
original_disappeared_count = cursor.fetchone()[0]
print(f"修改前消失品种统计数量: {original_disappeared_count}")

# 4. 测试修改后的消失品种统计逻辑
print("\n4. 修改后的消失品种统计逻辑:")
modified_disappeared_query = """
SELECT COUNT(*) FROM (
    SELECT registration_number
    FROM registration_history 
    WHERE recorded_at BETWEEN ? AND ?
    AND change_type = 'MISSING'
    GROUP BY registration_number
    HAVING 
        -- 确保该品种在本月之前没有MISSING状态的记录
        NOT EXISTS (
            SELECT 1 FROM registration_history rh2
            WHERE rh2.registration_number = registration_history.registration_number
            AND rh2.change_type = 'MISSING'
            AND rh2.recorded_at < ?
        )
)
"""
cursor.execute(modified_disappeared_query, (start_date, end_date, start_date))
modified_disappeared_count = cursor.fetchone()[0]
print(f"修改后消失品种统计数量: {modified_disappeared_count}")

# 5. 验证新增品种统计逻辑
print("\n5. 新增品种统计逻辑:")
new_query = """
SELECT COUNT(*) FROM registrations 
WHERE first_seen_date BETWEEN ? AND ?
"""
cursor.execute(new_query, (start_date, end_date))
new_count = cursor.fetchone()[0]
print(f"新增品种统计数量: {new_count}")

# 6. 检查具体的转A记录示例
print("\n6. 转A记录示例:")
sample_query = """
SELECT registration_number, MIN(recorded_at) as first_a_date
FROM registration_history
WHERE review_result = 'A'
AND recorded_at >= ?
GROUP BY registration_number
ORDER BY first_a_date DESC
LIMIT 5
"""
cursor.execute(sample_query, (start_date,))
samples = cursor.fetchall()
for sample in samples:
    print(f"登记号: {sample[0]}, 首次A状态日期: {sample[1]}")

# 关闭连接
conn.close()

print("\n=== 测试完成 ===")
print(f"\n修改效果:")
print(f"- 转A统计: {original_count} → {modified_count} (减少 {original_count - modified_count})")
print(f"- 消失品种统计: {original_disappeared_count} → {modified_disappeared_count} (减少 {original_disappeared_count - modified_disappeared_count})")
print(f"- 新增品种统计: {new_count} (保持不变)")
