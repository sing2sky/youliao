import subprocess
import sys
from datetime import datetime, timedelta

def generate_monthly_periods(start_date, end_date):
    """
    生成从开始日期到结束日期的月度时间段列表
    
    Args:
        start_date: 开始日期，格式为 'YYYY-MM-DD'
        end_date: 结束日期，格式为 'YYYY-MM-DD'
    
    Returns:
        时间段列表，每个元素为 (start, end) 元组
    """
    periods = []
    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d')
    
    current = start
    while current <= end:
        # 计算当月最后一天
        if current.month == 12:
            next_month = current.replace(year=current.year + 1, month=1, day=1)
        else:
            next_month = current.replace(month=current.month + 1, day=1)
        month_end = next_month - timedelta(days=1)
        
        # 确保不超过结束日期
        if month_end > end:
            month_end = end
        
        periods.append((current.strftime('%Y-%m-%d'), month_end.strftime('%Y-%m-%d')))
        current = next_month
    
    return periods

def batch_analyze(start_date, end_date):
    """
    批量分析多个时间段的记录变动情况
    
    Args:
        start_date: 开始日期，格式为 'YYYY-MM-DD'
        end_date: 结束日期，格式为 'YYYY-MM-DD'
    """
    print(f"=== 批量分析 {start_date} 到 {end_date} 期间的月度变动情况 ===\n")
    
    # 生成月度时间段
    periods = generate_monthly_periods(start_date, end_date)
    
    # 分析每个时间段
    for period in periods:
        start, end = period
        print(f"\n{'='*60}")
        print(f"分析 {start} 到 {end} 期间的变动情况")
        print(f"{'='*60}")
        
        # 执行分析脚本
        result = subprocess.run(
            [sys.executable, 'analyze_period_changes.py', start, end],
            capture_output=True,
            text=True
        )
        
        # 输出结果
        print(result.stdout)
        if result.stderr:
            print("错误输出:")
            print(result.stderr)

def main():
    # 默认分析2025年全年
    default_start = '2025-01-01'
    default_end = '2025-12-31'
    
    # 解析命令行参数
    if len(sys.argv) == 3:
        start_date = sys.argv[1]
        end_date = sys.argv[2]
    else:
        print(f"未提供日期参数，使用默认值: {default_start} 到 {default_end}")
        start_date = default_start
        end_date = default_end
    
    # 验证日期格式
    try:
        datetime.strptime(start_date, '%Y-%m-%d')
        datetime.strptime(end_date, '%Y-%m-%d')
    except ValueError:
        print("日期格式错误，请使用 YYYY-MM-DD 格式")
        return
    
    # 执行批量分析
    batch_analyze(start_date, end_date)

if __name__ == "__main__":
    main()