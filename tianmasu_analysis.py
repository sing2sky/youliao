import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re
from collections import Counter
from simple_vector_search import SimpleDrugFilingSearch

def analyze_tianmasu_suppliers():
    """分析天麻素各个原料厂家的备案情况"""
    
    # 初始化搜索系统
    search_system = SimpleDrugFilingSearch()
    
    # 加载数据
    print("正在加载向量数据...")
    search_system.create_vector_data(force_rebuild=False)
    
    # 获取原始数据
    df = search_system.data
    
    # 查找所有包含天麻素的记录
    print("\n正在搜索所有天麻素相关记录...")
    
    # 方法1：使用向量搜索找到相似记录
    vector_results = search_system.search_similar("天麻素", top_k=100)
    
    # 方法2：直接在数据中搜索关键词
    tianmasu_records = []
    for idx, row in df.iterrows():
        content = str(row[search_system.content_column])
        if '天麻素' in content:
            record = {
                'index': idx,
                'original_content': content,
                '变更类型': row.get('清洗后_变更类型', ''),
                '原料名称': row.get('清洗后_原料名称', ''),
                '原厂家': row.get('清洗后_原厂家', ''),
                '新厂家': row.get('清洗后_新厂家', ''),
                '申请日期': row.get('申请日期', '') if '申请日期' in row else ''
            }
            tianmasu_records.append(record)
    
    print(f"找到 {len(tianmasu_records)} 条天麻素相关记录")
    
    if not tianmasu_records:
        print("未找到天麻素相关记录")
        return
    
    # 分析厂家分布
    print("\n=== 天麻素原料厂家备案统计 ===")
    
    # 提取所有厂家信息
    all_factories = []
    for record in tianmasu_records:
        # 从新厂家字段提取
        if record['新厂家'] and not pd.isna(record['新厂家']):
            factories = extract_factories_from_text(str(record['新厂家']))
            all_factories.extend(factories)
        
        # 从原厂家字段提取
        if record['原厂家'] and not pd.isna(record['原厂家']):
            factories = extract_factories_from_text(str(record['原厂家']))
            all_factories.extend(factories)
        
        # 从原始内容中提取
        factories = extract_factories_from_text(record['original_content'])
        all_factories.extend(factories)
    
    # 统计厂家出现次数
    factory_counter = Counter(all_factories)
    
    print("\n📊 厂家备案数量排名:")
    for factory, count in factory_counter.most_common(20):
        print(f"  {factory}: {count} 次")
    
    # 分析变更类型分布
    print("\n📈 变更类型分布:")
    change_types = [r['变更类型'] for r in tianmasu_records if r['变更类型'] and not pd.isna(r['变更类型'])]
    change_counter = Counter(change_types)
    for change_type, count in change_counter.most_common():
        print(f"  {change_type}: {count} 次")
    
    # 分析时间趋势（如果有申请日期）
    if any('申请日期' in r and r['申请日期'] for r in tianmasu_records):
        print("\n📅 时间趋势分析:")
        
        # 提取日期信息
        dates = []
        for record in tianmasu_records:
            if '申请日期' in record and record['申请日期'] and not pd.isna(record['申请日期']):
                try:
                    date_str = str(record['申请日期'])
                    # 尝试解析日期格式
                    if len(date_str) >= 8:
                        dates.append(date_str[:10])  # 取前10个字符
                except:
                    pass
        
        if dates:
            # 按年份统计
            year_counter = Counter([d[:4] for d in dates if len(d) >= 4])
            print("\n按年份统计:")
            for year, count in sorted(year_counter.items()):
                print(f"  {year}年: {count} 次")
            
            # 近期备案分析（最近3年）
            current_year = datetime.now().year
            recent_years = [str(current_year - i) for i in range(3)]
            recent_counts = {year: year_counter.get(year, 0) for year in recent_years}
            
            print("\n近期备案趋势（最近3年）:")
            for year in recent_years:
                print(f"  {year}年: {recent_counts[year]} 次")
    
    # 显示详细的记录信息
    print("\n📋 详细记录信息:")
    for i, record in enumerate(tianmasu_records[:10]):  # 显示前10条
        print(f"\n--- 记录 {i+1} ---")
        print(f"内容: {record['original_content'][:100]}...")
        if record['变更类型']:
            print(f"变更类型: {record['变更类型']}")
        if record['新厂家']:
            print(f"新厂家: {record['新厂家']}")
        if record['原厂家']:
            print(f"原厂家: {record['原厂家']}")
        if record['申请日期']:
            print(f"申请日期: {record['申请日期']}")

def extract_factories_from_text(text: str) -> list:
    """从文本中提取厂家名称"""
    if pd.isna(text) or not text:
        return []
    
    text = str(text)
    factories = []
    
    # 多种模式匹配厂家名称
    patterns = [
        r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))',
        r'"([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))"',
        r'：([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))',
        r'为([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))',
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, text)
        factories.extend(matches)
    
    # 去重
    return list(set(factories))

def search_recent_tianmasu_records():
    """搜索近期的天麻素备案记录"""
    
    search_system = SimpleDrugFilingSearch()
    search_system.create_vector_data(force_rebuild=False)
    
    df = search_system.data
    
    # 查找最近的天麻素记录
    recent_keywords = [
        "近期天麻素",
        "2024年天麻素", 
        "2023年天麻素",
        "最新天麻素备案",
        "天麻素新增厂家"
    ]
    
    print("\n=== 近期天麻素备案搜索 ===")
    
    for keyword in recent_keywords:
        print(f"\n搜索关键词: {keyword}")
        results = search_system.search_similar(keyword, top_k=5)
        
        for result in results:
            if '天麻素' in result['original_content']:
                print(f"  相似度: {result['similarity']:.4f}")
                print(f"  内容: {result['original_content'][:80]}...")
                if '申请日期' in result:
                    print(f"  日期: {result['申请日期']}")

if __name__ == "__main__":
    # 执行全面分析
    analyze_tianmasu_suppliers()
    
    # 搜索近期记录
    search_recent_tianmasu_records()