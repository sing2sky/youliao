import sqlite3
import datetime

# 连接数据库
db_path = 'data/youliao_main.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== 转 A 统计逻辑测试报告 ===")

# 测试时间范围
start_date = '2026-02-01'
end_date = '2026-02-28'

print(f"\n测试时间范围: {start_date} 到 {end_date}")

# 1. 测试修改后的转A统计逻辑
print("\n1. 修改后的转A统计逻辑:")
transfer_a_query = """
SELECT COUNT(DISTINCT registration_number) FROM (
    SELECT 
        registration_number,
        review_result as current_status,
        (SELECT review_result FROM registration_history rh2
         WHERE rh2.registration_number = rh1.registration_number
         AND rh2.version_snapshot < rh1.version_snapshot
         ORDER BY rh2.version_snapshot DESC
         LIMIT 1) as previous_status,
        update_date,
        recorded_at,
        version_snapshot
    FROM registration_history rh1
    WHERE 
        change_type = 'UPDATED'
        AND review_result = 'A'
        AND update_date BETWEEN ? AND ?
    GROUP BY registration_number, recorded_at
    HAVING COUNT(*) = 1
)
WHERE 
    current_status = 'A'
    AND previous_status = 'I'
"""
cursor.execute(transfer_a_query, (start_date, end_date))
transfer_a_count = cursor.fetchone()[0]
print(f"转 A 统计数量: {transfer_a_count}")

# 2. 测试转A记录详情
print("\n2. 转 A 记录详情:")
transfer_a_detail_query = """
SELECT 
    registration_number,
    review_result as current_status,
    (SELECT review_result FROM registration_history rh2
     WHERE rh2.registration_number = rh1.registration_number
     AND rh2.version_snapshot < rh1.version_snapshot
     ORDER BY rh2.version_snapshot DESC
     LIMIT 1) as previous_status,
    update_date,
    recorded_at,
    version_snapshot
FROM registration_history rh1
WHERE 
    change_type = 'UPDATED'
    AND review_result = 'A'
    AND update_date BETWEEN ? AND ?
GROUP BY registration_number, recorded_at
HAVING COUNT(*) = 1
ORDER BY recorded_at DESC
LIMIT 10
"""
cursor.execute(transfer_a_detail_query, (start_date, end_date))
transfer_a_records = cursor.fetchall()

valid_transfer_count = 0
for i, record in enumerate(transfer_a_records, 1):
    registration_number = record[0]
    current_status = record[1]
    previous_status = record[2]
    update_date = record[3]
    recorded_at = record[4]
    version = record[5]
    
    if current_status == 'A' and previous_status == 'I':
        valid_transfer_count += 1
        print(f"{i}. 登记号: {registration_number}, 当前状态: {current_status}, 上一状态: {previous_status}, 更新日期: {update_date}, 记录时间: {recorded_at}, 版本: {version}")

print(f"\n有效转 A 记录数量: {valid_transfer_count}")

# 3. 测试最近趋势 API
print("\n3. 最近趋势 API 测试:")
trends_query = """
SELECT 
    rh.registration_number,
    r.variety_name,
    r.company_name,
    rh.review_result,
    rh.change_type,
    rh.changed_fields,
    rh.recorded_at,
    (SELECT review_result FROM registration_history rh2
     WHERE rh2.registration_number = rh.registration_number
     AND rh2.version_snapshot < rh.version_snapshot
     ORDER BY rh2.version_snapshot DESC
     LIMIT 1) as previous_status
FROM registration_history rh
JOIN registrations r ON rh.registration_number = r.registration_number
WHERE 
    rh.change_type = 'UPDATED'
    AND rh.review_result = 'A'
GROUP BY rh.registration_number, rh.recorded_at
HAVING COUNT(*) = 1
ORDER BY rh.recorded_at DESC
LIMIT 5
"""
cursor.execute(trends_query)
trends_records = cursor.fetchall()

# 过滤出从 I 到 A 的记录
trends_records = [record for record in trends_records if record[7] == 'I']

print(f"最近转 A 趋势记录数量: {len(trends_records)}")
for i, record in enumerate(trends_records, 1):
    registration_number = record[0]
    variety_name = record[1]
    company_name = record[2]
    review_result = record[3]
    previous_status = record[7]
    recorded_at = record[6]
    
    print(f"{i}. 品种: {variety_name}, 公司: {company_name}, 登记号: {registration_number}, 状态变化: {previous_status} → {review_result}, 记录时间: {recorded_at}")

# 4. 测试新增品种统计
print("\n4. 新增品种统计:")
new_query = """
SELECT COUNT(*) FROM registrations 
WHERE first_seen_date BETWEEN ? AND ?
"""
cursor.execute(new_query, (start_date, end_date))
new_count = cursor.fetchone()[0]
print(f"新增品种数量: {new_count}")

# 5. 测试消失品种统计
print("\n5. 消失品种统计:")
disappeared_query = """
SELECT COUNT(DISTINCT registration_number) FROM (
    SELECT 
        registration_number,
        change_type,
        update_date,
        recorded_at,
        version_snapshot
    FROM registration_history 
    WHERE 
        change_type = 'MISSING'
        AND update_date BETWEEN ? AND ?
    GROUP BY registration_number, recorded_at
    HAVING COUNT(*) = 1
)
"""
cursor.execute(disappeared_query, (start_date, end_date))
disappeared_count = cursor.fetchone()[0]
print(f"消失品种数量: {disappeared_count}")

# 关闭连接
conn.close()

print("\n=== 测试完成 ===")
print(f"\n最终统计结果:")
print(f"- 新增品种: {new_count}")
print(f"- 转 A 品种: {transfer_a_count}")
print(f"- 消失品种: {disappeared_count}")
