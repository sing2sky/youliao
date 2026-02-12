import sqlite3
from datetime import datetime
import os

# 连接数据库
def get_db_connection():
    conn = sqlite3.connect('data/youliao_main.db')
    conn.row_factory = sqlite3.Row
    return conn

# 从文件名中提取日期信息
def extract_date_from_filename(filename):
    """
    从文件名中提取日期信息，支持多种格式
    
    Args:
        filename: 文件名
    
    Returns:
        date: 提取的日期对象，如果无法提取则返回None
    """
    import re
    
    # 支持的日期格式正则表达式
    patterns = [
        r'cde(\d{6})',  # cde230201
        r'CDE(\d{6})',  # CDE240110
        r'cde(\d{8})',  # cde20230201
        r'CDE(\d{8})',  # CDE20240110
        r'(\d{4}-\d{2}-\d{2})',  # 2023-02-01
        r'(\d{8})',  # 20230201
    ]
    
    # 提取文件名（不含路径）
    basename = os.path.basename(filename)
    
    # 尝试匹配各种模式
    for pattern in patterns:
        match = re.search(pattern, basename, re.IGNORECASE)
        if match:
            date_str = match.group(1)
            
            # 尝试不同的日期格式解析
            if len(date_str) == 6:
                # YYMMDD 或 YYYYMM 格式
                try:
                    return datetime.strptime(date_str, '%y%m%d').date()
                except ValueError:
                    try:
                        return datetime.strptime(date_str, '%Y%m').date()
                    except ValueError:
                        continue
            elif len(date_str) == 8:
                # YYYYMMDD 格式
                try:
                    return datetime.strptime(date_str, '%Y%m%d').date()
                except ValueError:
                    continue
            elif '-' in date_str:
                # YYYY-MM-DD 格式
                try:
                    return datetime.strptime(date_str, '%Y-%m-%d').date()
                except ValueError:
                    continue
    
    return None

def check_import_status():
    """
    检查历史版本文件的导入状态
    """
    print("=== 检查历史版本文件导入状态 ===\n")
    
    # 获取数据库连接
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. 统计数据库中的记录数
        cursor.execute("SELECT COUNT(*) as count FROM registrations")
        total_records = cursor.fetchone()[0]
        print(f"数据库中总记录数: {total_records}")
        
        # 2. 查询最早和最晚的导入日期
        cursor.execute("SELECT MIN(first_seen_date) as earliest, MAX(first_seen_date) as latest FROM registrations")
        date_range = cursor.fetchone()
        earliest_date = date_range['earliest']
        latest_date = date_range['latest']
        print(f"最早导入日期: {earliest_date}")
        print(f"最晚导入日期: {latest_date}")
        
        # 3. 检查历史快照目录中的CSV文件
        print("\n=== 历史快照文件检查 ===")
        history_dir = 'history_snapshots'
        csv_files = [f for f in os.listdir(history_dir) if f.endswith('.csv')]
        
        print(f"历史快照目录中共有 {len(csv_files)} 个CSV文件")
        print("\n文件列表及日期提取结果:")
        print("-" * 80)
        
        # 按提取的日期排序文件
        files_with_dates = []
        for csv_file in csv_files:
            file_path = os.path.join(history_dir, csv_file)
            file_date = extract_date_from_filename(file_path)
            files_with_dates.append((file_date, csv_file))
        
        # 排序（按日期从早到晚）
        files_with_dates.sort(key=lambda x: x[0] if x[0] else datetime.max.date())
        
        for file_date, csv_file in files_with_dates:
            date_str = file_date.strftime('%Y-%m-%d') if file_date else '无法提取日期'
            print(f"{csv_file:<30} -> {date_str}")
        
        # 4. 分析导入状态
        print("\n=== 导入状态分析 ===")
        
        # 检查是否有文件未导入
        if files_with_dates:
            # 获取已提取日期的文件
            dated_files = [(d, f) for d, f in files_with_dates if d]
            
            if dated_files:
                # 按日期排序
                dated_files.sort(key=lambda x: x[0])
                
                # 检查最早的文件是否已导入
                earliest_file_date, earliest_file = dated_files[0]
                if earliest_date:
                    db_earliest = datetime.strptime(earliest_date, '%Y-%m-%d').date()
                    if db_earliest <= earliest_file_date:
                        print("✅ 最早的历史文件已导入")
                    else:
                        print("⚠️ 可能存在更早的历史文件未导入")
                else:
                    print("⚠️ 数据库中没有导入日期信息")
                
                # 检查最晚的文件是否已导入
                latest_file_date, latest_file = dated_files[-1]
                if latest_date:
                    db_latest = datetime.strptime(latest_date, '%Y-%m-%d').date()
                    if db_latest >= latest_file_date:
                        print("✅ 最晚的历史文件已导入")
                    else:
                        print("⚠️ 可能存在最新的历史文件未导入")
                else:
                    print("⚠️ 数据库中没有导入日期信息")
            else:
                print("⚠️ 无法从任何文件名中提取日期信息")
        
        # 5. 检查是否存在重复记录
        cursor.execute("SELECT registration_number, COUNT(*) as count FROM registrations GROUP BY registration_number HAVING count > 1")
        duplicate_records = cursor.fetchall()
        if duplicate_records:
            print(f"\n⚠️ 数据库中存在 {len(duplicate_records)} 个重复的登记号")
        else:
            print("\n✅ 数据库中没有重复的登记号")
        
    finally:
        conn.close()

if __name__ == "__main__":
    check_import_status()