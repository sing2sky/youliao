import sqlite3
import datetime

# 连接数据库
db_path = 'data/youliao_main.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== 消失品种列表 ===")

# 测试时间范围
start_date = '2026-02-01'
end_date = '2026-02-28'

print(f"\n时间范围: {start_date} 到 {end_date}")

# 查询消失品种
print("\n消失品种列表:")
missing_query = """
SELECT 
    rh1.registration_number,
    rh1.variety_name,
    rh1.company_name,
    rh1.update_date,
    rh1.recorded_at,
    rh1.version_snapshot
FROM registration_history rh1
INNER JOIN (
    SELECT 
        registration_number,
        MAX(version_snapshot) as max_version
    FROM registration_history
    WHERE 
        change_type = 'MISSING'
        AND update_date BETWEEN ? AND ?
    GROUP BY registration_number
) rh2 ON rh1.registration_number = rh2.registration_number AND rh1.version_snapshot = rh2.max_version
WHERE 
    rh1.change_type = 'MISSING'
    AND rh1.update_date BETWEEN ? AND ?
ORDER BY rh1.recorded_at DESC
"""
cursor.execute(missing_query, (start_date, end_date, start_date, end_date))
missing_records = cursor.fetchall()

print(f"消失品种数量: {len(missing_records)}")
for i, record in enumerate(missing_records, 1):
    registration_number = record[0]
    variety_name = record[1]
    company_name = record[2]
    update_date = record[3]
    recorded_at = record[4]
    version = record[5]
    
    print(f"{i}. 登记号: {registration_number}")
    print(f"   品种名称: {variety_name}")
    print(f"   公司名称: {company_name}")
    print(f"   更新日期: {update_date}")
    print(f"   记录时间: {recorded_at}")
    print(f"   版本: {version}")
    print()

# 关闭连接
conn.close()

print("=== 查询完成 ===")
