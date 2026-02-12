import csv
import json
from datetime import datetime
from backend.app.models.registration import SessionLocal, Registration, StatusAuditLog

# 读取CSV文件并转换为数据列表
def read_csv_file(file_path):
    """读取CSV文件数据到内存"""
    data_list = []
    
    try:
        with open(file_path, 'r', encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f)
            header = next(reader)
            print(f"表头: {header}")
            
            # 查找需要的字段索引
            sn_idx = header.index('登记号') if '登记号' in header else 0
            variety_name_idx = header.index('品种名称') if '品种名称' in header else 1
            company_name_idx = header.index('企业名称') if '企业名称' in header else 2
            company_address_idx = header.index('企业地址') if '企业地址' in header else 3
            product_source_idx = header.index('产品来源') if '产品来源' in header else 4
            package_specification_idx = header.index('包装规格') if '包装规格' in header else 5
            strength_specification_idx = header.index('规格') if '规格' in header else 6
            update_date_idx = header.index('更新日期') if '更新日期' in header else 7
            review_result_idx = header.index('与制剂共同审批审批结果') if '与制剂共同审批审批结果' in header else 8
            remarks_idx = header.index('备注') if '备注' in header else 9
            
            # 读取CSV数据
            sn_set = set()  # 用于去重
            duplicate_count = 0
            
            for i, row in enumerate(reader, 2):
                if not row or len(row) <= max(sn_idx, variety_name_idx, company_name_idx, company_address_idx, 
                                             product_source_idx, package_specification_idx, strength_specification_idx, 
                                             update_date_idx, review_result_idx, remarks_idx):
                    print(f"跳过行 {i}: 数据不完整")
                    continue
                
                try:
                    sn = row[sn_idx].strip()
                    variety_name = row[variety_name_idx].strip()
                    company_name = row[company_name_idx].strip()
                    company_address = row[company_address_idx].strip() if len(row) > company_address_idx else ''
                    product_source = row[product_source_idx].strip() if len(row) > product_source_idx else ''
                    package_specification = row[package_specification_idx].strip() if len(row) > package_specification_idx else ''
                    strength_specification = row[strength_specification_idx].strip() if len(row) > strength_specification_idx else ''
                    update_date_str = row[update_date_idx].strip() if len(row) > update_date_idx else ''
                    review_result = row[review_result_idx].strip() if len(row) > review_result_idx else ''
                    remarks = row[remarks_idx].strip() if len(row) > remarks_idx else ''
                    
                    if not sn:
                        print(f"跳过行 {i}: 登记号为空")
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
                    
                    # 解析日期
                    update_date = None
                    if update_date_str:
                        try:
                            update_date = datetime.strptime(update_date_str, '%Y-%m-%d').date()
                        except:
                            print(f"跳过行 {i}: 日期格式错误: {update_date_str}")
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
                        'remarks': remarks,
                        'first_seen_date': update_date or datetime.now().date(),
                        'sync_batch_id': f"BATCH_{datetime.now().strftime('%Y%m%d_%H%M')}",
                        'overseas_manufacturer': '',
                        'domestic_agent': ''
                    }
                    
                    data_list.append(data)
                    
                except Exception as e:
                    print(f"处理行 {i} 失败: {e}")
                    continue
            
            if duplicate_count > 0:
                print(f"总计跳过 {duplicate_count} 个重复登记号")
        
        if data_list:
            print(f"成功读取 {len(data_list)} 条数据到内存")
            return data_list
            
    except Exception as e:
        print(f"CSV读取失败: {e}")
    
    print(f"最终读取 {len(data_list)} 条数据")
    return data_list

# 全量校对同步函数
def sync_cde_data_with_full_validation(data_list, target_count, sync_batch_id):
    """基于全量校对的高精度数据同步"""
    # 1. 总量校对
    actual_count = len(data_list)
    print(f"\n--- 总量校对 ---")
    print(f"目标记录数: {target_count}")
    print(f"实际记录数: {actual_count}")
    
    if actual_count != target_count:
        print(f"❌ 总量不匹配，同步终止")
        return None
    
    print(f"✅ 总量匹配，开始全量校对同步")
    
    # 2. 初始化统计
    stats = {
        'new': 0,              # 新增品种
        'removed': 0,          # 减少品种
        'to_A': 0,             # 转获批(A)
        'to_I': 0,             # 重新在审(I)
        'silent_changes': 0,   # 静默变更记录数
        'updated': 0,          # 更新品种
        'unchanged': 0         # 未变品种
    }
    
    # 3. 创建数据库会话
    session = SessionLocal()
    
    try:
        # 4. 获取现有数据
        existing_data = {}
        for reg in session.query(Registration).all():
            existing_data[reg.registration_number] = reg
        
        # 5. 全量校对
        new_sns = set()
        changes_made = []  # 存储需要执行的变更
        
        for data in data_list:
            sn = data['registration_number']
            new_sns.add(sn)
            
            if sn not in existing_data:
                # 新增品种
                stats['new'] += 1
                changes_made.append(('add', data))
            else:
                # 现有品种，全字段对比
                old_reg = existing_data[sn]
                changed_fields = {}
                status_changed = False
                
                # 对比核心字段
                fields_to_compare = {
                    'variety_name': '品种名称',
                    'company_name': '企业名称',
                    'company_address': '企业地址',
                    'product_source': '产品来源',
                    'package_specification': '包装规格',
                    'strength_specification': '规格',
                    'update_date': '更新日期',
                    'review_result': '审批结果',
                    'remarks': '备注'
                }
                
                for field, field_name in fields_to_compare.items():
                    old_value = getattr(old_reg, field)
                    new_value = data[field]
                    
                    # 特殊处理日期类型
                    if isinstance(old_value, datetime):
                        old_value = old_value.date()
                    if isinstance(new_value, datetime):
                        new_value = new_value.date()
                    
                    if old_value != new_value:
                        changed_fields[field_name] = {
                            'old': str(old_value) if old_value else '',
                            'new': str(new_value) if new_value else ''
                        }
                        
                        # 检查状态变更
                        if field == 'review_result':
                            status_changed = True
                            if old_value == 'I' and new_value == 'A':
                                stats['to_A'] += 1
                            elif old_value == 'A' and new_value == 'I':
                                stats['to_I'] += 1
                
                if changed_fields:
                    # 有字段变更
                    if not status_changed:
                        # 静默变更（非状态变更）
                        stats['silent_changes'] += 1
                    stats['updated'] += 1
                    changes_made.append(('update', sn, data, changed_fields, old_reg.review_result))
                else:
                    # 无变更
                    stats['unchanged'] += 1
        
        # 6. 分析减少的品种
        existing_sns = set(existing_data.keys())
        removed_sns = existing_sns - new_sns
        stats['removed'] = len(removed_sns)
        
        # 7. 执行变更（批量提交）
        print(f"\n--- 执行变更 ---")
        print(f"准备执行 {len(changes_made)} 条变更")
        
        for change in changes_made:
            try:
                if change[0] == 'add':
                    # 新增
                    data = change[1]
                    new_reg = Registration(**data)
                    session.add(new_reg)
                    
                    # 记录首次登记日志
                    log = StatusAuditLog(
                        registration_number=data['registration_number'],
                        old_status=None,
                        new_status=data['review_result'],
                        event_date=data['update_date'] or datetime.now().date(),
                        changed_fields=json.dumps({'action': 'Initial Entry'}),
                        captured_at=datetime.now()
                    )
                    session.add(log)
                    
                elif change[0] == 'update':
                    # 更新
                    sn, data, changed_fields, old_status = change[1], change[2], change[3], change[4]
                    
                    # 更新主表
                    old_reg = existing_data[sn]
                    for key, value in data.items():
                        setattr(old_reg, key, value)
                    
                    # 记录变更日志
                    log = StatusAuditLog(
                        registration_number=sn,
                        old_status=old_status,
                        new_status=data['review_result'],
                        event_date=data['update_date'] or datetime.now().date(),
                        changed_fields=json.dumps(changed_fields),
                        captured_at=datetime.now()
                    )
                    session.add(log)
                    
            except Exception as e:
                print(f"执行变更失败: {e}")
                session.rollback()
                return None
        
        # 8. 提交变更
        session.commit()
        print(f"✅ 变更提交成功")
        
        # 9. 生成统计战报
        print(f"\n--- 情报局战报 ---")
        print(f"同步批次: {sync_batch_id}")
        print(f"✨ 新增品种: {stats['new']}")
        print(f"⚠️ 减少品种: {stats['removed']}")
        print(f"✅ 转获批(A): {stats['to_A']}")
        print(f"🔄 重新在审(I): {stats['to_I']}")
        print(f"🔍 静默变更记录数: {stats['silent_changes']}")
        print(f"📝 更新品种: {stats['updated']}")
        print(f"⏭️ 未变品种: {stats['unchanged']}")
        print(f"总计处理: {len(data_list)} 条数据")
        
        return stats
        
    except Exception as e:
        print(f"同步过程失败: {e}")
        session.rollback()
        return None
    finally:
        session.close()

# 主函数
def main():
    # 配置参数
    csv_file = 'history_snapshots/CDE240110.csv'
    target_count = 16216  # 预期记录数（16217行 - 1行表头）
    sync_batch_id = f"BATCH_{datetime.now().strftime('%Y%m%d_%H%M')}"
    
    # 读取数据到内存
    print("--- 数据暂存阶段 ---")
    data_list = read_csv_file(csv_file)
    
    if not data_list:
        print("❌ 无数据可同步")
        return
    
    # 执行全量校对同步
    print("\n--- 同步执行阶段 ---")
    result = sync_cde_data_with_full_validation(data_list, target_count, sync_batch_id)
    
    if result:
        print("\n✅ 高精度数据同步完成")
    else:
        print("\n❌ 同步失败")

if __name__ == "__main__":
    main()