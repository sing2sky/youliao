import sqlite3

# 连接数据库
conn = sqlite3.connect('data/youliao_main.db')
cursor = conn.cursor()

# 查询数据库中的日期格式
print('数据库中的日期格式:')
cursor.execute('SELECT update_date FROM registrations WHERE update_date IS NOT NULL LIMIT 5')
for row in cursor.fetchall():
    date_value = row[0]
    print(f'值: {date_value}, 类型: {type(date_value)}')

# 查询CSV中的日期格式（从文件中读取）
print('\nCSV中的日期格式:')
import csv
import os
from datetime import datetime

# 读取CSV文件
try:
    with open('history_snapshots/CDE260201.csv', 'r', encoding='gbk', newline='') as f:
        reader = csv.reader(f)
        header = next(reader)
        update_date_idx = header.index('更新日期') if '更新日期' in header else 6
        
        # 读取前5个日期值
        for i, row in enumerate(reader, 2):
            if i > 7:  # 只读取前5个
                break
            if len(row) > update_date_idx:
                date_str = row[update_date_idx].strip()
                if date_str:
                    # 尝试解析日期
                    date_formats = ['%Y-%m-%d', '%Y/%m/%d', '%Y年%m月%d日', '%Y-%m', '%Y/%m']
                    for fmt in date_formats:
                        try:
                            date_obj = datetime.strptime(date_str, fmt).date()
                            print(f'原始值: {date_str}, 解析后: {date_obj}, 类型: {type(date_obj)}')
                            break
                        except ValueError:
                            continue
                else:
                    print('空日期值')
except Exception as e:
    print(f'读取CSV失败: {e}')

# 关闭数据库连接
conn.close()