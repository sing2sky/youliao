import csv
from datetime import datetime
from backend.app.models.models import SessionLocal, sync_cde_data, get_removed_count

# 读取CSV文件并转换为数据列表
def read_csv_file(file_path):
    data_list = []
    
    # 尝试使用csv模块正确处理
    try:
        with open(file_path, 'r', encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f)
            header = next(reader)
            print(f"表头: {header}")
            
            # 查找需要的字段索引
            sn_idx = header.index('登记号') if '登记号' in header else 0
            product_name_idx = header.index('品种名称') if '品种名称' in header else 1
            company_name_idx = header.index('企业名称') if '企业名称' in header else 2
            update_date_idx = header.index('更新日期') if '更新日期' in header else 7
            status_idx = header.index('与制剂共同审批审批结果') if '与制剂共同审批审批结果' in header else 8
            
            print(f"字段索引 - 登记号: {sn_idx}, 品种名称: {product_name_idx}, 企业名称: {company_name_idx}, 更新日期: {update_date_idx}, 状态: {status_idx}")
            
            # 读取CSV数据
            sn_set = set()  # 用于去重
            duplicate_count = 0
            
            for i, row in enumerate(reader, 2):
                if not row or len(row) <= max(sn_idx, product_name_idx, company_name_idx, update_date_idx, status_idx):
                    print(f"跳过行 {i}: 数据不完整")
                    continue
                
                try:
                    sn = row[sn_idx].strip()
                    product_name = row[product_name_idx].strip()
                    company_name = row[company_name_idx].strip()
                    update_date_str = row[update_date_idx].strip()
                    status = row[status_idx].strip()
                    
                    if not sn:
                        print(f"跳过行 {i}: 登记号为空")
                        continue
                    
                    # 去重
                    if sn in sn_set:
                        duplicate_count += 1
                        if duplicate_count <= 10:  # 只显示前10个重复
                            print(f"跳过行 {i}: 登记号 {sn} 重复")
                        elif duplicate_count == 11:
                            print("... 更多重复项已跳过")
                        continue
                    sn_set.add(sn)
                    
                    # 解析日期
                    last_update = None
                    if update_date_str:
                        try:
                            last_update = datetime.strptime(update_date_str, '%Y-%m-%d').date()
                        except:
                            print(f"跳过行 {i}: 日期格式错误: {update_date_str}")
                            continue
                    
                    # 构建数据
                    data = {
                        'sn': sn,
                        'product_name': product_name,
                        'company_name': company_name,
                        'status': status,
                        'last_update': last_update
                    }
                    
                    data_list.append(data)
                    
                except Exception as e:
                    print(f"处理行 {i} 失败: {e}")
                    continue
            
            if duplicate_count > 0:
                print(f"总计跳过 {duplicate_count} 个重复登记号")
        
        if data_list:
            print(f"成功读取 {len(data_list)} 条数据")
            return data_list
            
    except Exception as e:
        print(f"CSV读取失败: {e}")
    
    print(f"最终读取 {len(data_list)} 条数据")
    return data_list

# 主函数
def main():
    # CSV文件路径
    csv_file = 'history_snapshots/cde230201.csv'
    
    # 读取CSV数据
    print(f"正在读取文件: {csv_file}")
    data_list = read_csv_file(csv_file)
    print(f"读取到 {len(data_list)} 条数据")
    
    # 确定导入时间点（使用文件名中的日期）
    # 从文件名 cde230201.csv 提取日期 2023-02-01
    import_date = '2023-02-01'
    current_batch = f"BATCH_{import_date.replace('-', '')}_0000"
    print(f"导入批次: {current_batch}")
    
    # 创建数据库会话
    session = SessionLocal()
    
    try:
        # 执行数据同步
        print("正在导入数据...")
        results = sync_cde_data(session, data_list, current_batch)
        removed = get_removed_count(session, current_batch)
        
        # 打印导入结果
        print(f"--- 导入结果 ---")
        print(f"文件: {csv_file}")
        print(f"导入时间点: {import_date}")
        print(f"✨ 新增品种: {results['new']}")
        print(f"✅ 转获批(A): {results['to_A']}")
        print(f"🔄 重新在审(I): {results['to_I']}")
        print(f"⚠️ 减少/消失品种: {removed}")
        print(f"📝 更新品种: {results['updated']}")
        print(f"⏭️ 跳过品种: {results['skipped']}")
        print(f"总计处理: {len(data_list)} 条数据")
        
    finally:
        # 关闭会话
        session.close()

if __name__ == "__main__":
    main()