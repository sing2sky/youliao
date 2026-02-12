from datetime import datetime
from backend.app.models.models import SessionLocal, init_db, sync_cde_data, get_removed_count

# 初始化数据库
init_db()

# 创建数据库会话
session = SessionLocal()

# 模拟一次导入
test_data = [
    # 模拟新增
    {"sn": "Y20260000008", "product_name": "克立硼罗", "company_name": "江苏联环", "status": "I", "last_update": datetime.strptime("2026-02-03", "%Y-%m-%d").date()},
    # 模拟转 A (假设数据库里原本是 I)
    {"sn": "Y20250001422", "product_name": "琥珀酸曲格列汀", "company_name": "迪嘉药业", "status": "A", "last_update": datetime.strptime("2026-02-03", "%Y-%m-%d").date()}
]

# 执行统计
current_batch = "BATCH_20260203_1900"
results = sync_cde_data(session, test_data, current_batch)
removed = get_removed_count(session, current_batch)

print(f"--- 情报局战报 ---")
print(f"✨ 新增品种: {results['new']}")
print(f"✅ 转获批(A): {results['to_A']}")
print(f"🔄 重新在审(I): {results['to_I']}")
print(f"⚠️ 减少/消失品种: {removed}")
print(f"📝 更新品种: {results['updated']}")
print(f"⏭️ 跳过品种: {results['skipped']}")

# 关闭会话
session.close()