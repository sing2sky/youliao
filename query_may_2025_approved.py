from datetime import datetime
from backend.app.models.registration import Base, engine, SessionLocal, StatusAuditLog, Registration, init_db

# 查询2025年5月转A的品种
def query_may_2025_approved():
    """查询2025年5月期间从其他状态变为'A'（批准）状态的品种"""
    print("=== 查询2025年5月转A的品种 ===")
    
    # 初始化数据库
    init_db()
    
    # 创建数据库会话
    session = SessionLocal()
    
    try:
        # 定义2025年5月的时间范围
        start_date = datetime(2025, 5, 1).date()
        end_date = datetime(2025, 5, 31).date()
        
        # 执行查询：查找2025年5月从其他状态变为'A'的记录
        approval_logs = session.query(StatusAuditLog).filter(
            StatusAuditLog.event_date >= start_date,
            StatusAuditLog.event_date <= end_date,
            StatusAuditLog.old_status != 'A',  # 排除原状态已是A的情况
            StatusAuditLog.new_status == 'A'     # 新状态为A
        ).all()
        
        print(f"查询结果数量: {len(approval_logs)}")
        print("\n--- 2025年5月转A的品种 ---\n")
        
        if approval_logs:
            print("2025年5月转A的品种:")
            for i, log in enumerate(approval_logs, 1):
                # 获取对应的注册信息
                registration = session.query(Registration).filter_by(
                    registration_number=log.registration_number
                ).first()
                
                print(f"记录 {i}:")
                print(f"登记号: {log.registration_number}")
                print(f"转A日期: {log.event_date}")
                print(f"原状态: {log.old_status}")
                print(f"新状态: {log.new_status}")
                
                if registration:
                    print(f"品种名称: {registration.variety_name}")
                    print(f"企业名称: {registration.company_name}")
                
                print(f"变更详情: {log.changed_fields}")
                print("-" * 80)
        else:
            print("2025年5月未找到转A的品种")
            
        # 额外查询：直接查询2025年5月首次出现且状态为A的品种
        print("\n--- 2025年5月首次出现且状态为A的品种 ---\n")
        
        may_2025_new_approvals = session.query(Registration).filter(
            Registration.first_seen_date >= start_date,
            Registration.first_seen_date <= end_date,
            Registration.review_result == 'A'
        ).all()
        
        print(f"2025年5月首次出现且状态为A的品种数量: {len(may_2025_new_approvals)}")
        
        if may_2025_new_approvals:
            print("\n详细信息:")
            for i, reg in enumerate(may_2025_new_approvals, 1):
                print(f"记录 {i}:")
                print(f"登记号: {reg.registration_number}")
                print(f"品种名称: {reg.variety_name}")
                print(f"企业名称: {reg.company_name}")
                print(f"首次出现日期: {reg.first_seen_date}")
                print(f"审批结果: {reg.review_result}")
                print("-" * 80)
        
    finally:
        session.close()

if __name__ == "__main__":
    query_may_2025_approved()
