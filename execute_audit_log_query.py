from datetime import datetime
from backend.app.models.registration import Base, engine, SessionLocal, StatusAuditLog, init_db

# 执行审计日志查询
def execute_audit_log_query():
    """执行查询，查看2025年期间状态变更日志中包含review_result变更的前10条记录"""
    print("=== 执行审计日志查询 ===")
    
    # 初始化数据库
    init_db()
    
    # 创建数据库会话
    session = SessionLocal()
    
    try:
        # 执行查询
        # 使用SQLAlchemy ORM执行查询，等效于：SELECT registration_number, changed_fields, event_date FROM status_audit_logs WHERE event_date BETWEEN '2025-01-01' AND '2025-12-31' AND changed_fields LIKE '%review_result%' LIMIT 10;
        start_date = datetime(2025, 1, 1).date()
        end_date = datetime(2025, 12, 31).date()
        
        records = session.query(
            StatusAuditLog.registration_number,
            StatusAuditLog.changed_fields,
            StatusAuditLog.event_date
        ).filter(
            StatusAuditLog.event_date >= start_date,
            StatusAuditLog.event_date <= end_date,
            StatusAuditLog.changed_fields.like('%review_result%')
        ).limit(10).all()
        
        print(f"查询结果数量: {len(records)}")
        print("\n--- 详细变更记录 ---\n")
        
        if records:
            print("符合条件的前10条记录:")
            for i, record in enumerate(records, 1):
                print(f"记录 {i}:")
                print(f"登记号: {record.registration_number}")
                print(f"变更日期: {record.event_date}")
                print(f"变更字段: {record.changed_fields}")
                print("-" * 80)
        else:
            print("未找到符合条件的变更记录")
            
        # 额外分析：统计包含review_result变更的总记录数
        total_count = session.query(StatusAuditLog).filter(
            StatusAuditLog.event_date >= start_date,
            StatusAuditLog.event_date <= end_date,
            StatusAuditLog.changed_fields.like('%review_result%')
        ).count()
        
        print(f"\n2025年期间包含review_result变更的总记录数: {total_count}")
        
    finally:
        session.close()

if __name__ == "__main__":
    execute_audit_log_query()
