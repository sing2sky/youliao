import json
from datetime import datetime
from backend.app.models.registration import Base, engine, SessionLocal, Registration, StatusAuditLog, init_db

# 检查数据库导入的时间点
def check_import_dates():
    """检查数据库中导入的时间点，按时间顺序列出"""
    print("=== 数据库导入时间点检查 ===")
    
    # 创建数据库会话
    session = SessionLocal()
    
    try:
        # 1. 获取所有导入时间点
        print("--- 导入时间点统计 ---")
        
        # 查询所有状态变更日志的event_date
        logs = session.query(StatusAuditLog).all()
        
        # 提取并去重时间点
        import_dates = set()
        for log in logs:
            if log.event_date:
                import_dates.add(log.event_date)
        
        # 按时间排序
        sorted_dates = sorted(import_dates)
        
        print(f"总计导入时间点数: {len(sorted_dates)}")
        print("\n导入时间点列表:")
        
        for i, date in enumerate(sorted_dates, 1):
            print(f"{i}. {date}")
        
        # 2. 分析每个时间点的导入情况
        print("\n--- 每个时间点的导入详情 ---")
        
        for date in sorted_dates:
            # 统计该时间点的状态变更日志数
            logs_count = session.query(StatusAuditLog).filter_by(event_date=date).count()
            
            # 统计该时间点的新增品种数
            new_count = session.query(StatusAuditLog).filter(
                StatusAuditLog.event_date == date,
                StatusAuditLog.old_status == None
            ).count()
            
            # 统计该时间点标记为Missing的品种数
            missing_count = session.query(StatusAuditLog).filter(
                StatusAuditLog.event_date == date,
                StatusAuditLog.new_status == 'Missing'
            ).count()
            
            # 统计该时间点的更新品种数
            update_count = logs_count - new_count - missing_count
            
            print(f"\n{date}:")
            print(f"  状态变更日志数: {logs_count}")
            print(f"  新增品种数: {new_count}")
            print(f"  更新品种数: {update_count}")
            print(f"  标记为Missing的品种数: {missing_count}")
        
        # 3. 分析时间点的连续性
        print("\n--- 时间点连续性分析 ---")
        
        if len(sorted_dates) >= 2:
            print("时间间隔分析:")
            
            for i in range(len(sorted_dates) - 1):
                current_date = sorted_dates[i]
                next_date = sorted_dates[i + 1]
                interval = (next_date - current_date).days
                print(f"{current_date} 到 {next_date}: {interval} 天")
            
            # 检查是否有月份缺失
            print("\n月份覆盖检查:")
            
            # 提取年月
            year_months = {f"{date.year}-{date.month:02d}" for date in sorted_dates}
            print(f"覆盖的年月数: {len(year_months)}")
            print("覆盖的年月:", sorted(year_months))
        
        # 4. 分析系统当前状态
        print("\n--- 系统当前状态分析 ---")
        
        # 统计当前不同状态的品种数
        active_count = session.query(Registration).filter_by(discovery_status='Active').count()
        missing_count = session.query(Registration).filter_by(discovery_status='Missing').count()
        
        print(f"当前Active品种数: {active_count}")
        print(f"当前Missing品种数: {missing_count}")
        print(f"总品种数: {active_count + missing_count}")
        
        # 5. 最近导入时间点分析
        if sorted_dates:
            latest_date = sorted_dates[-1]
            print(f"\n最近导入时间点: {latest_date}")
            
            # 统计最近导入的详细情况
            latest_logs = session.query(StatusAuditLog).filter_by(event_date=latest_date).all()
            
            print(f"最近导入的日志数: {len(latest_logs)}")
            
            # 分析最近导入的变更类型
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
            
            print("最近导入的变更类型:")
            for change_type, count in change_types.items():
                print(f"  {change_type}: {count}")
        
        # 6. 数据完整性验证
        print("\n--- 数据完整性验证 ---")
        
        # 检查是否有重复的登记号
        registration_count = session.query(Registration).count()
        distinct_sn_count = session.query(Registration.registration_number).distinct().count()
        
        print(f"登记号总数: {registration_count}")
        print(f"不同登记号数: {distinct_sn_count}")
        print(f"登记号唯一性: {'✅' if registration_count == distinct_sn_count else '❌'}")
        
        # 7. 系统时间覆盖范围
        if sorted_dates:
            earliest_date = sorted_dates[0]
            latest_date = sorted_dates[-1]
            
            print(f"\n系统时间覆盖范围:")
            print(f"最早时间点: {earliest_date}")
            print(f"最晚时间点: {latest_date}")
            print(f"覆盖时长: {(latest_date - earliest_date).days} 天")
        
    finally:
        session.close()

# 分析导入数据的趋势
def analyze_import_trend():
    """分析导入数据的趋势"""
    print("\n=== 导入数据趋势分析 ===")
    
    # 创建数据库会话
    session = SessionLocal()
    
    try:
        # 获取所有导入时间点
        logs = session.query(StatusAuditLog).all()
        import_dates = set()
        for log in logs:
            if log.event_date:
                import_dates.add(log.event_date)
        sorted_dates = sorted(import_dates)
        
        if len(sorted_dates) >= 2:
            print("导入数据量趋势:")
            
            # 计算每个时间点的导入数据量
            data_volumes = []
            for date in sorted_dates:
                count = session.query(StatusAuditLog).filter_by(event_date=date).count()
                data_volumes.append((date, count))
            
            for date, count in data_volumes:
                print(f"{date}: {count} 条日志")
            
            # 分析数据量变化趋势
            print("\n数据量变化趋势:")
            for i in range(len(data_volumes) - 1):
                current_date, current_count = data_volumes[i]
                next_date, next_count = data_volumes[i + 1]
                change = next_count - current_count
                change_rate = (change / current_count * 100) if current_count > 0 else 0
                print(f"{current_date} → {next_date}: {'+' if change >= 0 else ''}{change} ({change_rate:.2f}%)")
        
    finally:
        session.close()

if __name__ == "__main__":
    # 初始化数据库
    init_db()
    
    # 检查导入时间点
    check_import_dates()
    
    # 分析导入趋势
    analyze_import_trend()
