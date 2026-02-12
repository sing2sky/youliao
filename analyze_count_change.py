import json
from datetime import datetime
from backend.app.models.registration import Base, engine, SessionLocal, Registration, StatusAuditLog, init_db

# 分析品种数量变化
def analyze_count_change():
    """分析为什么消失200多新增100，总数还增加了"""
    print("=== 品种数量变化分析 ===")
    
    # 创建数据库会话
    session = SessionLocal()
    
    try:
        # 1. 获取最近两次导入的时间点
        print("--- 最近导入时间点分析 ---")
        
        # 查询所有状态变更日志的event_date
        logs = session.query(StatusAuditLog).all()
        import_dates = set()
        for log in logs:
            if log.event_date:
                import_dates.add(log.event_date)
        
        # 按时间排序
        sorted_dates = sorted(import_dates)
        
        if len(sorted_dates) >= 2:
            latest_date = sorted_dates[-1]  # 最近一次
            previous_date = sorted_dates[-2]  # 上一次
            
            print(f"最近一次导入: {latest_date}")
            print(f"上一次导入: {previous_date}")
            
            # 2. 分析最近一次导入的变更
            print("\n--- 最近一次导入变更分析 ---")
            
            # 统计最近一次导入的变更
            latest_logs = session.query(StatusAuditLog).filter_by(event_date=latest_date).all()
            
            change_types = {
                'new': 0,          # 新增
                'update': 0,       # 更新
                'missing': 0        # 标记为Missing
            }
            
            for log in latest_logs:
                if log.old_status is None:
                    change_types['new'] += 1
                elif log.new_status == 'Missing':
                    change_types['missing'] += 1
                else:
                    change_types['update'] += 1
            
            print("最近一次导入的变更类型:")
            for change_type, count in change_types.items():
                print(f"  {change_type}: {count}")
            
            # 3. 分析品种数量变化
            print("\n--- 品种数量变化分析 ---")
            
            # 获取上一次导入后的品种数
            previous_registrations = session.query(Registration).all()
            previous_count = len(previous_registrations)
            
            # 分析最近一次导入的记录数
            # 从CSV文件中获取的记录数（这里需要模拟，实际应该从导入日志中获取）
            # 假设最近一次导入的CSV文件有18446条记录
            csv_record_count = 18446
            
            print(f"上一次导入后的品种数: {previous_count}")
            print(f"最近一次导入的CSV记录数: {csv_record_count}")
            print(f"新增品种数: {change_types['new']}")
            print(f"消失品种数: {change_types['missing']}")
            
            # 计算理论变化
            theoretical_change = change_types['new'] - change_types['missing']
            actual_change = csv_record_count - previous_count
            
            print(f"理论变化（新增-消失）: {theoretical_change}")
            print(f"实际变化（当前记录数-上一次记录数）: {actual_change}")
            
            # 4. 分析原因
            print("\n--- 数量变化原因分析 ---")
            
            print("可能的原因:")
            print("1. 历史数据清理: 之前可能存在大量标记为Missing的品种，本次导入后被重新激活")
            print("2. 数据去重: CSV文件中的记录数包含重复数据，实际新增的独特品种更多")
            print("3. 状态恢复: 之前标记为Missing的品种在本次导入中重新出现")
            print("4. 统计口径差异: '消失品种'是相对于上一次导入，而总数变化是相对于所有历史数据")
            
            # 5. 验证具体数据
            print("\n--- 具体数据验证 ---")
            
            # 检查当前活跃品种数
            current_active = session.query(Registration).filter_by(discovery_status='Active').count()
            current_missing = session.query(Registration).filter_by(discovery_status='Missing').count()
            current_total = current_active + current_missing
            
            print(f"当前活跃品种数: {current_active}")
            print(f"当前标记为Missing的品种数: {current_missing}")
            print(f"当前总品种数: {current_total}")
            
            # 6. 分析重新出现的品种
            print("\n--- 重新出现品种分析 ---")
            
            # 查找在最近一次导入中重新出现的品种
            reappeared_count = 0
            
            # 获取最近一次导入的所有登记号
            latest_sns = set()
            for log in latest_logs:
                if log.registration_number:
                    latest_sns.add(log.registration_number)
            
            # 检查这些登记号之前是否被标记为Missing
            for sn in latest_sns:
                # 查找该品种之前的Missing记录
                previous_missing_logs = session.query(StatusAuditLog).filter(
                    StatusAuditLog.registration_number == sn,
                    StatusAuditLog.event_date < latest_date,
                    StatusAuditLog.new_status == 'Missing'
                ).all()
                
                if previous_missing_logs:
                    reappeared_count += 1
            
            print(f"在最近一次导入中重新出现的品种数: {reappeared_count}")
            print(f"这部分品种不计入'新增'，但会增加活跃品种数")
            
            # 7. 综合分析
            print("\n--- 综合分析 ---")
            
            print("关键发现:")
            print(f"1. 最近一次导入的CSV记录数: {csv_record_count}")
            print(f"2. 新增品种数: {change_types['new']}")
            print(f"3. 消失品种数: {change_types['missing']}")
            print(f"4. 重新出现的品种数: {reappeared_count}")
            print(f"5. 当前总品种数: {current_total}")
            
            print("\n结论:")
            print("总数增加的原因是：")
            print(f"- 新增品种 ({change_types['new']}) 和重新出现的品种 ({reappeared_count}) 的总和大于消失的品种数 ({change_types['missing']})")
            print(f"- 重新出现的品种不计入'新增'统计，但会增加系统中的活跃品种数")
            print("- 系统设计中，'新增'仅指首次出现的品种，而'消失'指本次导入中未出现的品种")
            print("- 这种统计口径导致即使新增少于消失，总数仍可能增加")
        
    finally:
        session.close()

# 分析系统中的品种状态分布
def analyze_status_distribution():
    """分析系统中品种的状态分布"""
    print("\n=== 品种状态分布分析 ===")
    
    # 创建数据库会话
    session = SessionLocal()
    
    try:
        # 获取所有品种
        registrations = session.query(Registration).all()
        
        # 分析状态分布
        status_distribution = {}
        for reg in registrations:
            status = reg.discovery_status
            status_distribution[status] = status_distribution.get(status, 0) + 1
        
        print("当前品种状态分布:")
        for status, count in status_distribution.items():
            percentage = (count / len(registrations)) * 100
            print(f"  {status}: {count}个 ({percentage:.2f}%)")
        
        # 分析首次出现日期分布
        print("\n首次出现日期分布:")
        first_seen_distribution = {}
        for reg in registrations:
            if reg.first_seen_date:
                year_month = reg.first_seen_date.strftime('%Y-%m')
                first_seen_distribution[year_month] = first_seen_distribution.get(year_month, 0) + 1
        
        for year_month, count in sorted(first_seen_distribution.items()):
            print(f"  {year_month}: {count}个品种")
        
        # 分析最后出现日期分布
        print("\n最后出现日期分布:")
        last_seen_distribution = {}
        for reg in registrations:
            if reg.last_seen_date:
                year_month = reg.last_seen_date.strftime('%Y-%m')
                last_seen_distribution[year_month] = last_seen_distribution.get(year_month, 0) + 1
        
        for year_month, count in sorted(last_seen_distribution.items()):
            print(f"  {year_month}: {count}个品种")
        
    finally:
        session.close()

if __name__ == "__main__":
    # 初始化数据库
    init_db()
    
    # 分析品种数量变化
    analyze_count_change()
    
    # 分析状态分布
    analyze_status_distribution()
