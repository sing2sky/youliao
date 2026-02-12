import csv
import json
import re
from datetime import datetime, date
import sqlite3
import os
import sys

# 从文件名中提取日期信息
def extract_date_from_filename(filename):
    """
    从文件名中提取日期信息，支持多种格式
    
    Args:
        filename: 文件名
    
    Returns:
        date: 提取的日期对象，如果无法提取则返回None
    """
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

# 全角转半角函数
def full_to_half(text):
    """将全角字符转换为半角字符"""
    if not text:
        return text
    
    result = ""
    for char in text:
        code = ord(char)
        if code == 0x3000:
            # 全角空格转半角空格
            result += ' '
        elif 0xFF01 <= code <= 0xFF5E:
            # 全角字符转半角字符
            result += chr(code - 0xFEE0)
        else:
            # 其他字符保持不变
            result += char
    return result

# 数据清洗函数
def clean_data(data):
    """清洗数据，包括strip和全角转半角"""
    cleaned_data = {}
    for key, value in data.items():
        if isinstance(value, str):
            # 先全角转半角，再strip
            cleaned_data[key] = full_to_half(value).strip()
        else:
            cleaned_data[key] = value
    return cleaned_data

# 读取CSV文件并转换为数据列表
def read_csv_file(file_path):
    """读取CSV文件数据到内存"""
    data_list = []
    
    try:
        # 尝试多种编码方式
        encodings = ['utf-8-sig', 'utf-8', 'gbk', 'gb2312']
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding, newline='') as f:
                    reader = csv.reader(f)
                    header = next(reader)
                    print(f"使用编码 {encoding} 成功读取表头: {header}")
                    
                    # 查找需要的字段索引
                    sn_idx = header.index('登记号') if '登记号' in header else 0
                    variety_name_idx = header.index('品种名称') if '品种名称' in header else 1
                    company_name_idx = header.index('企业名称') if '企业名称' in header else 2
                    company_address_idx = header.index('企业地址') if '企业地址' in header else 3
                    # 处理表头中的空格
                    product_source_key = '产品来源' if '产品来源' in header else '产品 来源'
                    product_source_idx = header.index(product_source_key) if product_source_key in header else 4
                    package_specification_idx = header.index('包装规格') if '包装规格' in header else 5
                    # 检查是否有'规格'字段
                    strength_specification_idx = header.index('规格') if '规格' in header else -1
                    update_date_idx = header.index('更新日期') if '更新日期' in header else 6
                    # 处理不同的审批结果字段名
                    review_result_key = '与制剂共同审批审批结果' if '与制剂共同审批审批结果' in header else '与制剂共同审评审批结果'
                    review_result_idx = header.index(review_result_key) if review_result_key in header else 7
                    remarks_idx = header.index('备注') if '备注' in header else -1
                    
                    # 读取CSV数据
                    sn_set = set()  # 用于去重
                    duplicate_count = 0
                        
                    for i, row in enumerate(reader, 2):
                        if not row or len(row) <= max([idx for idx in [sn_idx, variety_name_idx, company_name_idx, company_address_idx, 
                                                                     product_source_idx, package_specification_idx, update_date_idx, 
                                                                     review_result_idx] if idx >= 0]):
                            continue
                        
                        try:
                            sn = row[sn_idx].strip()
                            variety_name = row[variety_name_idx].strip()
                            company_name = row[company_name_idx].strip()
                            company_address = row[company_address_idx].strip() if len(row) > company_address_idx else ''
                            product_source = row[product_source_idx].strip() if len(row) > product_source_idx else ''
                            package_specification = row[package_specification_idx].strip() if len(row) > package_specification_idx else ''
                            strength_specification = row[strength_specification_idx].strip() if strength_specification_idx >= 0 and len(row) > strength_specification_idx else ''
                            update_date_str = row[update_date_idx].strip() if len(row) > update_date_idx else ''
                            review_result = row[review_result_idx].strip() if len(row) > review_result_idx else ''
                            remarks = row[remarks_idx].strip() if remarks_idx >= 0 and len(row) > remarks_idx else ''
                            
                            if not sn:
                                continue
                            
                            # 去重
                            if sn in sn_set:
                                duplicate_count += 1
                                if duplicate_count <= 10:
                                    print(f"跳过行 {i}: 登记号 {sn} 重复")
                                elif duplicate_count == 11:
                                    print("... 更多重复项已跳过")
                                continue
                            sn_set.add(sn)
                            
                            # 解析日期 - 支持多种格式
                            update_date = None
                            if update_date_str:
                                try:
                                    # 尝试多种日期格式
                                    date_formats = ['%Y-%m-%d', '%Y/%m/%d', '%Y年%m月%d日', '%Y-%m', '%Y/%m']
                                    for fmt in date_formats:
                                        try:
                                            update_date = datetime.strptime(update_date_str, fmt).date()
                                            break
                                        except ValueError:
                                            continue
                                except Exception as e:
                                    print(f"日期解析失败: {e}")
                                    continue
                            
                            # 构建数据
                            data = {
                                'registration_number': sn,
                                'variety_name': variety_name,
                                'company_name': company_name,
                                'company_address': company_address,
                                'product_source': product_source,
                                'package_specification': package_specification,
                                'strength_specification': strength_specification,
                                'update_date': update_date,
                                'review_result': review_result,
                                'remarks': remarks
                            }
                            
                            # 清洗数据
                            cleaned_data = clean_data(data)
                            data_list.append(cleaned_data)
                            
                        except Exception as e:
                            print(f"处理行 {i} 失败: {e}")
                            continue
                        
                    if duplicate_count > 0:
                        print(f"总计跳过 {duplicate_count} 个重复登记号")
                    
                    if data_list:
                        print(f"成功读取 {len(data_list)} 条数据到内存")
                        return data_list
                    break
            except UnicodeDecodeError:
                continue
        else:
            print("所有编码尝试失败")
            return data_list
            
    except Exception as e:
        print(f"CSV读取失败: {e}")
    
    print(f"最终读取 {len(data_list)} 条数据")
    return data_list

# 合并多个CSV文件的函数
def merge_csv_files(csv_files):
    """
    合并多个CSV文件，以registration_number为唯一键，取update_date最新的数据
    
    Args:
        csv_files: CSV文件路径列表
    
    Returns:
        合并后的数据列表
    """
    print("\n--- 数据合并阶段 ---")
    merged_data_dict = {}
    
    for csv_file in csv_files:
        print(f"读取文件: {csv_file}")
        file_data = read_csv_file(csv_file)
        print(f"文件 {csv_file} 读取到 {len(file_data)} 条数据")
        
        for data in file_data:
            reg_num = data['registration_number']
            if reg_num not in merged_data_dict:
                # 新登记号，直接添加
                merged_data_dict[reg_num] = data
            else:
                # 已有登记号，比较update_date
                existing_data = merged_data_dict[reg_num]
                existing_date = existing_data.get('update_date')
                current_date = data.get('update_date')
                
                # 如果当前数据的update_date更新，则替换
                if current_date and existing_date:
                    if current_date > existing_date:
                        merged_data_dict[reg_num] = data
                elif current_date and not existing_date:
                    # 当前数据有日期，已有数据没有，替换
                    merged_data_dict[reg_num] = data
                # 其他情况（已有数据有日期，当前数据没有），保持原有数据
    
    merged_data_list = list(merged_data_dict.values())
    print(f"\n合并完成，共 {len(merged_data_list)} 条唯一数据")
    return merged_data_list

# 数据库操作函数
def get_db_connection():
    """获取数据库连接"""
    conn = sqlite3.connect('data/youliao_main.db')
    conn.row_factory = sqlite3.Row
    return conn

# 快照对比导入函数
def snapshot_import(data_list, import_date):
    """
    采用快照对比算法的导入函数，基于版本号进行追踪
    
    Args:
        data_list: 数据列表
        import_date: 导入日期
    """
    print(f"\n--- 快照对比导入阶段 (导入日期: {import_date}) ---")
    
    # 初始化统计
    stats = {
        'new': 0,              # 新增品种
        'updated': 0,          # 更新品种
        'missing': 0,          # 缺失品种
        'unchanged': 0,        # 未变品种
        'history_records': 0   # 历史记录数
    }
    
    # 获取数据库连接
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. 获取当前所有登记号
        cursor.execute("SELECT registration_number FROM registrations")
        existing_regs = {row[0] for row in cursor.fetchall()}
        print(f"当前数据库中有 {len(existing_regs)} 个登记号")
        
        # 2. 处理新数据
        new_regs = set()
        
        for data in data_list:
            reg_num = data['registration_number']
            new_regs.add(reg_num)
            
            # 检查是否存在
            cursor.execute(
                "SELECT * FROM registrations WHERE registration_number = ?",
                (reg_num,)
            )
            existing = cursor.fetchone()
            
            if not existing:
                # 新增记录
                stats['new'] += 1
                version = 1
                
                # 插入主表
                cursor.execute('''
                    INSERT INTO registrations (
                        registration_number, variety_name, company_name, company_address, 
                        product_source, package_specification, strength_specification, 
                        update_date, review_result, remarks, version, 
                        first_seen_date, discovery_status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    data['registration_number'],
                    data['variety_name'],
                    data['company_name'],
                    data['company_address'],
                    data['product_source'],
                    data['package_specification'],
                    data['strength_specification'],
                    data['update_date'],
                    data['review_result'],
                    data['remarks'],
                    version,
                    import_date,
                    'Active'
                ))
                
                # 插入历史表
                cursor.execute('''
                    INSERT INTO registration_history (
                        registration_number, variety_name, company_name, company_address, 
                        product_source, package_specification, strength_specification, 
                        update_date, review_result, remarks, version_snapshot, 
                        change_type, changed_fields
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    data['registration_number'],
                    data['variety_name'],
                    data['company_name'],
                    data['company_address'],
                    data['product_source'],
                    data['package_specification'],
                    data['strength_specification'],
                    data['update_date'],
                    data['review_result'],
                    data['remarks'],
                    version,
                    'CREATED',
                    json.dumps([])  # 新增记录，无变更字段
                ))
                stats['history_records'] += 1
                
            else:
                # 现有记录，对比所有字段
                changed_fields = []
                need_update = False
                
                # 对比所有业务字段
                fields_to_compare = [
                    'variety_name', 'company_name', 'company_address',
                    'product_source', 'package_specification', 'strength_specification',
                    'update_date', 'review_result', 'remarks'
                ]
                
                for field in fields_to_compare:
                    old_value = existing[field]
                    new_value = data[field]
                    
                    # 处理日期类型
                    if field == 'update_date':
                        # 统一日期类型进行比较
                        old_date = None
                        new_date = None
                        
                        # 转换旧值（数据库中的值，可能是字符串）
                        if old_value:
                            if isinstance(old_value, str):
                                try:
                                    old_date = datetime.strptime(old_value, '%Y-%m-%d').date()
                                except:
                                    pass
                            elif isinstance(old_value, date):
                                old_date = old_value
                        
                        # 转换新值（CSV中的值，可能是date对象）
                        if new_value:
                            if isinstance(new_value, date):
                                new_date = new_value
                            elif isinstance(new_value, str):
                                try:
                                    new_date = datetime.strptime(new_value, '%Y-%m-%d').date()
                                except:
                                    pass
                        
                        # 比较日期值
                        if old_date != new_date:
                            changed_fields.append(field)
                            need_update = True
                    else:
                        # 处理字符串类型
                        # 统一处理None和空字符串
                        old_str = str(old_value).strip() if old_value is not None else ''
                        new_str = str(new_value).strip() if new_value is not None else ''
                        if old_str != new_str:
                            changed_fields.append(field)
                            need_update = True
                
                if need_update:
                    # 需要更新，版本号递增
                    stats['updated'] += 1
                    version = existing['version'] + 1
                    
                    # 更新主表
                    cursor.execute('''
                        UPDATE registrations SET
                            variety_name = ?,
                            company_name = ?,
                            company_address = ?,
                            product_source = ?,
                            package_specification = ?,
                            strength_specification = ?,
                            update_date = ?,
                            review_result = ?,
                            remarks = ?,
                            version = ?,
                            discovery_status = 'Active'
                        WHERE registration_number = ?
                    ''', (
                        data['variety_name'],
                        data['company_name'],
                        data['company_address'],
                        data['product_source'],
                        data['package_specification'],
                        data['strength_specification'],
                        data['update_date'],
                        data['review_result'],
                        data['remarks'],
                        version,
                        reg_num
                    ))
                    
                    # 插入历史表（全量快照）
                    cursor.execute('''
                        INSERT INTO registration_history (
                            registration_number, variety_name, company_name, company_address, 
                            product_source, package_specification, strength_specification, 
                            update_date, review_result, remarks, version_snapshot, 
                            change_type, changed_fields
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        data['registration_number'],
                        data['variety_name'],
                        data['company_name'],
                        data['company_address'],
                        data['product_source'],
                        data['package_specification'],
                        data['strength_specification'],
                        data['update_date'],
                        data['review_result'],
                        data['remarks'],
                        version,
                        'UPDATED',
                        json.dumps(changed_fields)
                    ))
                    stats['history_records'] += 1
                else:
                    # 未变
                    stats['unchanged'] += 1
        
        # 3. 处理缺失品种
        missing_regs = existing_regs - new_regs
        stats['missing'] = len(missing_regs)
        
        for reg_num in missing_regs:
            # 获取当前信息
            cursor.execute(
                "SELECT * FROM registrations WHERE registration_number = ?",
                (reg_num,)
            )
            existing = cursor.fetchone()
            
            if existing:
                version = existing['version'] + 1
                
                # 更新主表状态
                cursor.execute(
                    "UPDATE registrations SET discovery_status = 'Suspected_Missing', version = ? WHERE registration_number = ?",
                    (version, reg_num)
                )
                
                # 插入历史表
                cursor.execute('''
                    INSERT INTO registration_history (
                        registration_number, variety_name, company_name, company_address, 
                        product_source, package_specification, strength_specification, 
                        update_date, review_result, remarks, version_snapshot, 
                        change_type, changed_fields
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    existing['registration_number'],
                    existing['variety_name'],
                    existing['company_name'],
                    existing['company_address'],
                    existing['product_source'],
                    existing['package_specification'],
                    existing['strength_specification'],
                    existing['update_date'],
                    existing['review_result'],
                    existing['remarks'],
                    version,
                    'MISSING',
                    json.dumps(['discovery_status'])
                ))
                stats['history_records'] += 1
        
        # 4. 提交事务
        conn.commit()
        print("\n✅ 变更提交成功")
        
        # 5. 输出统计
        print("\n--- 导入统计 ---")
        print(f"导入日期: {import_date}")
        print(f"✨ 新增品种: {stats['new']}")
        print(f"📝 更新品种: {stats['updated']}")
        print(f"⚠️ 缺失品种: {stats['missing']}")
        print(f"⏭️ 未变品种: {stats['unchanged']}")
        print(f"📋 历史记录数: {stats['history_records']}")
        print(f"总计处理: {len(data_list)} 条数据")
        
        return stats
    except Exception as e:
        print(f"导入过程失败: {e}")
        conn.rollback()
        return None
    finally:
        conn.close()

# 验证数据库结构
def verify_database_structure():
    """验证数据库结构"""
    print("\n--- 验证数据库结构 ---")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 检查表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = {row[0] for row in cursor.fetchall()}
        
        required_tables = {'registrations', 'registration_history'}
        if required_tables.issubset(tables):
            print("✅ 数据库表结构完整")
            
            # 检查主表结构
            print("\n--- 主表 registrations 结构 ---")
            cursor.execute("PRAGMA table_info(registrations);")
            for column in cursor.fetchall():
                print(f"  {column[1]} ({column[2]})")
            
            # 检查历史表结构
            print("\n--- 历史表 registration_history 结构 ---")
            cursor.execute("PRAGMA table_info(registration_history);")
            for column in cursor.fetchall():
                print(f"  {column[1]} ({column[2]})")
            
            return True
        else:
            print("❌ 数据库表结构不完整")
            print(f"当前表: {tables}")
            print(f"需要表: {required_tables}")
            return False
            
    finally:
        conn.close()

# 主函数
def main():
    # 解析命令行参数
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  单个文件导入: python intelligent_import.py <csv_file>")
        print("  多个文件导入: python intelligent_import.py <csv_file1> <csv_file2> ...")
        return
    
    # 获取文件列表
    csv_files = sys.argv[1:]
    
    # 验证文件存在
    for csv_file in csv_files:
        if not os.path.exists(csv_file):
            print(f"❌ 文件不存在: {csv_file}")
            return
    
    # 1. 验证数据库结构
    if not verify_database_structure():
        print("❌ 数据库结构验证失败，请先运行 rebuild_database_v2.py")
        return
    
    # 2. 读取数据
    print("--- 数据读取阶段 ---")
    if len(csv_files) == 1:
        # 单个文件模式
        csv_file = csv_files[0]
        data_list = read_csv_file(csv_file)
        # 从文件名提取日期
        import_date = extract_date_from_filename(csv_file)
        if not import_date:
            print("⚠️ 无法从文件名提取日期，使用当前日期")
            import_date = datetime.now().date()
    else:
        # 多文件合并模式
        data_list = merge_csv_files(csv_files)
        # 从文件列表中提取最新的日期
        import_dates = []
        for csv_file in csv_files:
            file_date = extract_date_from_filename(csv_file)
            if file_date:
                import_dates.append(file_date)
        if import_dates:
            import_date = max(import_dates)
        else:
            print("⚠️ 无法从文件名提取日期，使用当前日期")
            import_date = datetime.now().date()
    
    if not data_list:
        print("❌ 无数据可导入")
        return
    
    # 3. 快照对比导入
    print("\n--- 开始快照对比导入 ---")
    result = snapshot_import(data_list, import_date)
    
    if result:
        print("\n✅ 快照对比导入完成")
    else:
        print("\n❌ 快照对比导入失败")

if __name__ == "__main__":
    main()
