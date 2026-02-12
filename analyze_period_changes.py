import sqlite3
import json
from datetime import datetime, timedelta

# 连接数据库
def get_db_connection():
    conn = sqlite3.connect('data/youliao_main.db')
    conn.row_factory = sqlite3.Row
    return conn

def get_time_granularity(start_date, end_date):
    """
    根据开始和结束日期计算时间粒度
    
    Args:
        start_date: 开始日期，格式为 'YYYY-MM-DD'
        end_date: 结束日期，格式为 'YYYY-MM-DD'
    
    Returns:
        时间粒度：'day', 'week', 'month', 'year'
    """
    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d')
    delta = end - start
    
    if delta.days < 7:
        return 'day'
    elif delta.days < 31:
        return 'week'
    elif delta.days < 365:
        return 'month'
    else:
        return 'year'

def get_time_format(granularity):
    """
    根据时间粒度返回对应的时间格式
    
    Args:
        granularity: 时间粒度
    
    Returns:
        时间格式字符串
    """
    formats = {
        'day': '%Y-%m-%d',
        'week': '%Y-W%W',  # ISO周格式
        'month': '%Y-%m',
        'year': '%Y'
    }
    return formats.get(granularity, '%Y-%m')

def analyze_period_changes(start_date, end_date):
    """
    分析两个时间点之间的记录变动情况
    
    Args:
        start_date: 开始日期，格式为 'YYYY-MM-DD'
        end_date: 结束日期，格式为 'YYYY-MM-DD'
    
    Returns:
        分析结果字典
    """
    print(f"=== 分析 {start_date} 到 {end_date} 期间的记录变动情况 ===\n")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 计算时间粒度
        granularity = get_time_granularity(start_date, end_date)
        print(f"时间粒度: {granularity}")
        
        # 1. 统计新增记录
        print("1. 统计新增记录：")
        cursor.execute('''
            SELECT COUNT(*) as count
            FROM registrations
            WHERE first_seen_date >= ? AND first_seen_date <= ?
        ''', (start_date, end_date))
        new_count = cursor.fetchone()[0]
        print(f"新增记录数: {new_count} 个")
        
        # 2. 统计删减记录
        print("\n2. 统计删减记录：")
        cursor.execute('''
            SELECT COUNT(*) as count
            FROM registration_history
            WHERE change_type = 'MISSING'
              AND update_date >= ? AND update_date <= ?
        ''', (start_date, end_date))
        deleted_count = cursor.fetchone()[0]
        print(f"删减记录数: {deleted_count} 个")
        
        # 3. 统计转A记录
        print("\n3. 统计转A记录：")
        # 查找从非A状态转为A状态的记录，基于版本序列分析
        cursor.execute('''
            WITH status_changes AS (
                SELECT 
                    registration_number,
                    review_result as new_status,
                    LAG(review_result) OVER (PARTITION BY registration_number ORDER BY version_snapshot) as old_status,
                    update_date
                FROM registration_history
            )
            SELECT COUNT(*) as count
            FROM status_changes
            WHERE old_status IS NOT NULL
              AND old_status != 'A' 
              AND new_status = 'A'
              AND update_date >= ? 
              AND update_date <= ?
        ''', (start_date, end_date))
        transfer_a_count = cursor.fetchone()[0]
        print(f"转A记录数: {transfer_a_count} 个")
        
        # 4. 统计转I记录
        print("\n4. 统计转I记录：")
        # 查找从非I状态转为I状态的记录，基于版本序列分析
        cursor.execute('''
            WITH status_changes AS (
                SELECT 
                    registration_number,
                    review_result as new_status,
                    LAG(review_result) OVER (PARTITION BY registration_number ORDER BY version_snapshot) as old_status,
                    update_date
                FROM registration_history
            )
            SELECT COUNT(*) as count
            FROM status_changes
            WHERE old_status IS NOT NULL
              AND old_status != 'I' 
              AND new_status = 'I'
              AND update_date >= ? 
              AND update_date <= ?
        ''', (start_date, end_date))
        transfer_i_count = cursor.fetchone()[0]
        print(f"转I记录数: {transfer_i_count} 个")
        
        # 5. 统计总变动情况
        print("\n5. 统计总变动情况：")
        cursor.execute('''
            SELECT COUNT(*) as count
            FROM registration_history
            WHERE update_date >= ? AND update_date <= ?
        ''', (start_date, end_date))
        total_changes = cursor.fetchone()[0]
        print(f"总变动记录数: {total_changes} 个")
        
        # 6. 分析变动类型分布
        print("\n6. 分析变动类型分布：")
        cursor.execute('''
            SELECT 
                change_type,
                COUNT(*) as count
            FROM registration_history
            WHERE update_date >= ? AND update_date <= ?
            GROUP BY change_type
            ORDER BY count DESC
        ''', (start_date, end_date))
        change_types = cursor.fetchall()
        print("变动类型分布：")
        for row in change_types:
            change_type = row['change_type']
            count = row['count']
            percentage = (count / total_changes) * 100 if total_changes > 0 else 0
            print(f"   {change_type}: {count} 个 ({percentage:.1f}%)")
        
        # 7. 分析字段变更情况
        print("\n7. 分析字段变更情况：")
        cursor.execute('''
            SELECT 
                changed_fields,
                COUNT(*) as count
            FROM registration_history
            WHERE update_date >= ? AND update_date <= ?
              AND changed_fields IS NOT NULL
              AND changed_fields != '[]'
            GROUP BY changed_fields
            ORDER BY count DESC
            LIMIT 10
        ''', (start_date, end_date))
        field_changes = cursor.fetchall()
        print("最常见的字段变更组合（前10种）：")
        print("\n变更字段组合                                数量")
        print("-" * 60)
        
        for row in field_changes:
            changed_fields = row['changed_fields']
            count = row['count']
            try:
                fields = json.loads(changed_fields)
                field_str = ', '.join(fields)
                if len(field_str) > 40:
                    field_str = field_str[:37] + '...'
                print(f"{field_str:40}    {count:6}")
            except:
                print(f"{changed_fields[:40]}...    {count:6}")
        
        # 8. 时间粒度分析
        print(f"\n8. {granularity}分析：")
        time_format = get_time_format(granularity)
        if granularity == 'day':
            time_sql = "strftime('%Y-%m-%d', update_date) as time_unit"
        elif granularity == 'week':
            time_sql = "strftime('%Y-W%W', update_date) as time_unit"
        elif granularity == 'month':
            time_sql = "strftime('%Y-%m', update_date) as time_unit"
        else:  # year
            time_sql = "strftime('%Y', update_date) as time_unit"
        
        cursor.execute(f'''
            SELECT 
                {time_sql},
                COUNT(*) as total_count,
                SUM(CASE WHEN change_type = 'CREATED' THEN 1 ELSE 0 END) as new_count,
                SUM(CASE WHEN change_type = 'MISSING' THEN 1 ELSE 0 END) as deleted_count,
                SUM(CASE WHEN changed_fields LIKE '%review_result%' THEN 1 ELSE 0 END) as status_change_count
            FROM registration_history
            WHERE update_date >= ? AND update_date <= ?
            GROUP BY time_unit
            ORDER BY time_unit
        ''', (start_date, end_date))
        time_data = cursor.fetchall()
        
        print(f"\{granularity}       总变动数  新增数  删减数  状态变更数")
        print("-" * 60)
        
        for row in time_data:
            time_unit = row['time_unit']
            total = row['total_count']
            new = row['new_count']
            deleted = row['deleted_count']
            status_change = row['status_change_count']
            print(f"{time_unit}    {total:6}    {new:4}    {deleted:4}    {status_change:6}")
        
        # 9. 生成总结报告
        print("\n9. 总结报告：")
        print(f"\n=== {start_date} 到 {end_date} 期间分析报告 ===")
        print(f"1. 新增记录数: {new_count} 个")
        print(f"2. 删减记录数: {deleted_count} 个")
        print(f"3. 转A记录数: {transfer_a_count} 个")
        print(f"4. 转I记录数: {transfer_i_count} 个")
        print(f"5. 总变动记录数: {total_changes} 个")
        
        # 计算净变化
        net_change = new_count - deleted_count
        print(f"6. 净变化: {'+' if net_change > 0 else ''}{net_change} 个")
        
        # 分析主要变动类型
        if change_types:
            top_change = change_types[0]
            print(f"7. 主要变动类型: {top_change['change_type']} ({top_change['count']}次)")
        
        print("\n=== 分析完成 ===")
        
        # 构建分析结果字典
        result = {
            'start_date': start_date,
            'end_date': end_date,
            'granularity': granularity,
            'stats': {
                'new_count': new_count,
                'deleted_count': deleted_count,
                'transfer_a_count': transfer_a_count,
                'transfer_i_count': transfer_i_count,
                'total_changes': total_changes,
                'net_change': net_change
            },
            'change_types': [
                {'type': row['change_type'], 'count': row['count']}
                for row in change_types
            ],
            'time_data': [
                {
                    'time_unit': row['time_unit'],
                    'total_count': row['total_count'],
                    'new_count': row['new_count'],
                    'deleted_count': row['deleted_count'],
                    'status_change_count': row['status_change_count']
                }
                for row in time_data
            ]
        }
        
        return result
        
    finally:
        conn.close()

def main():
    # 默认分析2025年全年
    default_start = '2025-01-01'
    default_end = '2025-12-31'
    
    # 解析命令行参数
    import sys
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
    
    # 执行分析
    analyze_period_changes(start_date, end_date)

if __name__ == "__main__":
    main()