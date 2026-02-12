import csv
from datetime import datetime

# 分析CSV文件数据情况
def analyze_csv_file(file_path):
    total_lines = 0
    header_lines = 1
    data_lines = 0
    empty_update_date = 0
    duplicate_sn = 0
    other_errors = 0
    valid_data = 0
    
    sn_set = set()
    
    try:
        with open(file_path, 'r', encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f)
            
            # 读取表头
            header = next(reader)
            total_lines += 1
            
            print(f"表头: {header}")
            
            # 查找需要的字段索引
            sn_idx = header.index('登记号') if '登记号' in header else 0
            update_date_idx = header.index('更新日期') if '更新日期' in header else 7
            
            print(f"字段索引 - 登记号: {sn_idx}, 更新日期: {update_date_idx}")
            
            # 分析数据行
            for i, row in enumerate(reader, 2):
                total_lines += 1
                data_lines += 1
                
                try:
                    # 检查行长度
                    if len(row) <= max(sn_idx, update_date_idx):
                        other_errors += 1
                        continue
                    
                    # 检查登记号
                    sn = row[sn_idx].strip()
                    if not sn:
                        other_errors += 1
                        continue
                    
                    # 检查更新日期
                    update_date_str = row[update_date_idx].strip()
                    if not update_date_str:
                        empty_update_date += 1
                        continue
                    
                    # 检查重复
                    if sn in sn_set:
                        duplicate_sn += 1
                        continue
                    sn_set.add(sn)
                    
                    # 检查日期格式
                    try:
                        datetime.strptime(update_date_str, '%Y-%m-%d')
                        valid_data += 1
                    except:
                        other_errors += 1
                        continue
                        
                except Exception as e:
                    other_errors += 1
                    continue
        
        # 打印分析结果
        print(f"\n--- CSV文件分析结果 ---")
        print(f"文件: {file_path}")
        print(f"总行数: {total_lines}")
        print(f"数据行数: {data_lines}")
        print(f"有效数据: {valid_data}")
        print(f"\n未导入原因:")
        print(f"1. 更新日期为空: {empty_update_date}")
        print(f"2. 登记号重复: {duplicate_sn}")
        print(f"3. 其他错误: {other_errors}")
        print(f"\n总计未导入: {empty_update_date + duplicate_sn + other_errors}")
        print(f"导入率: {valid_data / data_lines:.2%}")
        
    except Exception as e:
        print(f"分析失败: {e}")

if __name__ == "__main__":
    analyze_csv_file('history_snapshots/cde230201.csv')