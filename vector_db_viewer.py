import pandas as pd
import numpy as np
import os
from pathlib import Path
from simple_vector_search import SimpleDrugFilingSearch

def view_vector_database():
    """查看向量数据库的详细内容"""
    
    print("🔍 向量数据库查看工具")
    print("=" * 60)
    
    # 初始化搜索系统
    search_system = SimpleDrugFilingSearch()
    
    # 加载数据
    print("\n📂 正在加载向量数据...")
    search_system.create_vector_data(force_rebuild=False)
    
    # 获取数据
    df = search_system.data
    embeddings = search_system.embeddings
    
    print(f"✅ 数据加载完成")
    print(f"📊 总记录数: {len(df):,} 条")
    print(f"🔢 向量维度: {embeddings.shape[1]} 维")
    print(f"📏 向量数量: {embeddings.shape[0]:,} 个")
    
    # 显示数据概览
    print("\n" + "=" * 60)
    print("📋 数据概览")
    print("=" * 60)
    
    print(f"\n📄 数据列名 ({len(df.columns)} 列):")
    for i, col in enumerate(df.columns):
        print(f"  {i+1:2d}. {col}")
    
    # 显示前几条记录
    print(f"\n📝 前5条记录示例:")
    print("-" * 80)
    
    content_col = search_system.content_column
    for i in range(min(5, len(df))):
        record = df.iloc[i]
        print(f"\n📌 记录 {i+1}:")
        print(f"   原始内容: {record[content_col][:100]}...")
        
        # 显示清洗后的字段
        cleaned_cols = [col for col in df.columns if col.startswith('清洗后_')]
        for col in cleaned_cols:
            if not pd.isna(record[col]) and record[col]:
                print(f"   {col}: {record[col]}")
    
    # 向量数据查看
    print("\n" + "=" * 60)
    print("🧮 向量数据查看")
    print("=" * 60)
    
    print(f"\n📐 向量形状: {embeddings.shape}")
    print(f"💾 向量数据类型: {embeddings.dtype}")
    print(f"📈 向量值范围: [{embeddings.min():.4f}, {embeddings.max():.4f}]")
    
    # 显示前几个向量的部分维度
    print(f"\n🔢 前3个向量的前10个维度值:")
    for i in range(min(3, len(embeddings))):
        vector_slice = embeddings[i][:10]
        print(f"   向量{i+1}: [{', '.join(f'{v:.4f}' for v in vector_slice)}...]")
    
    # 统计信息
    print("\n" + "=" * 60)
    print("📊 数据统计信息")
    print("=" * 60)
    
    # 文本长度统计
    if content_col in df.columns:
        text_lengths = df[content_col].astype(str).str.len()
        print(f"\n📏 文本长度统计:")
        print(f"   平均长度: {text_lengths.mean():.1f} 字符")
        print(f"   最小长度: {text_lengths.min()} 字符")
        print(f"   最大长度: {text_lengths.max()} 字符")
        print(f"   长度分布: {text_lengths.describe()}")
    
    # 缺失值统计
    print(f"\n❓ 缺失值统计:")
    missing_stats = df.isnull().sum()
    for col, missing_count in missing_stats.items():
        if missing_count > 0:
            missing_pct = missing_count / len(df) * 100
            print(f"   {col}: {missing_count} 条缺失 ({missing_pct:.1f}%)")
    
    # 文件信息
    print("\n" + "=" * 60)
    print("💾 文件存储信息")
    print("=" * 60)
    
    files = ['智能清洗后的原料药备案260107.csv', 'filing_simple_data.pkl']
    for filename in files:
        filepath = Path(filename)
        if filepath.exists():
            size_mb = filepath.stat().st_size / (1024 * 1024)
            print(f"📁 {filename}: {size_mb:.2f} MB")

def search_and_view_records():
    """搜索并查看特定记录"""
    
    search_system = SimpleDrugFilingSearch()
    search_system.create_vector_data()
    
    print("\n" + "=" * 60)
    print("🔎 记录搜索功能")
    print("=" * 60)
    
    # 示例搜索
    test_queries = [
        "天麻素",
        "浙江诚意", 
        "原料药供应商",
        "注射液"
    ]
    
    for query in test_queries:
        print(f"\n🔍 搜索: '{query}'")
        print("-" * 40)
        
        results = search_system.search_similar(query, top_k=3)
        
        for i, result in enumerate(results):
            print(f"\n  第{i+1}条结果 (相似度: {result['similarity']:.4f}):")
            print(f"    内容: {result['original_content'][:80]}...")
            
            # 显示清洗后的信息
            cleaned_info = []
            for key in result.keys():
                if key.startswith('清洗后_') and not pd.isna(result[key]) and result[key]:
                    cleaned_info.append(f"{key}: {result[key]}")
            
            if cleaned_info:
                print("    清洗信息: " + "; ".join(cleaned_info))

def analyze_data_patterns():
    """分析数据模式"""
    
    search_system = SimpleDrugFilingSearch()
    search_system.create_vector_data()
    df = search_system.data
    
    print("\n" + "=" * 60)
    print("📈 数据模式分析")
    print("=" * 60)
    
    # 变更类型分析
    if '清洗后_变更类型' in df.columns:
        change_types = df['清洗后_变更类型'].dropna()
        if len(change_types) > 0:
            print(f"\n🔄 变更类型分布:")
            type_counts = change_types.value_counts()
            for change_type, count in type_counts.items():
                pct = count / len(change_types) * 100
                print(f"   {change_type}: {count} 次 ({pct:.1f}%)")
    
    # 厂家分析
    print(f"\n🏭 厂家信息分析:")
    
    # 从新厂家字段统计
    if '清洗后_新厂家' in df.columns:
        new_factories = df['清洗后_新厂家'].dropna()
        if len(new_factories) > 0:
            # 提取厂家名称
            factory_names = []
            for factory_text in new_factories:
                factories = extract_factories(str(factory_text))
                factory_names.extend(factories)
            
            if factory_names:
                from collections import Counter
                factory_counter = Counter(factory_names)
                print(f"   发现 {len(factory_counter)} 个不同厂家")
                print(f"   出现次数最多的厂家:")
                for factory, count in factory_counter.most_common(5):
                    print(f"     {factory}: {count} 次")
    
    # 文本模式分析
    print(f"\n📝 文本模式分析:")
    content_samples = df[search_system.content_column].head(10)
    
    common_patterns = [
        (r'同意.*增加', '新增备案'),
        (r'同意.*变更为', '变更备案'), 
        (r'原料药.*供应商', '供应商相关'),
        (r'注射液', '注射液相关'),
        (r'片$', '片剂相关')
    ]
    
    pattern_counts = {}
    for pattern, pattern_name in common_patterns:
        count = df[search_system.content_column].str.contains(pattern, na=False).sum()
        pattern_counts[pattern_name] = count
    
    for pattern_name, count in pattern_counts.items():
        pct = count / len(df) * 100
        print(f"   {pattern_name}: {count} 次 ({pct:.1f}%)")

def extract_factories(text):
    """从文本中提取厂家名称"""
    import re
    
    patterns = [
        r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团))',
        r'"([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团))"',
    ]
    
    factories = []
    for pattern in patterns:
        matches = re.findall(pattern, text)
        factories.extend(matches)
    
    return list(set(factories))

def interactive_exploration():
    """交互式探索功能"""
    
    search_system = SimpleDrugFilingSearch()
    search_system.create_vector_data()
    
    print("\n" + "=" * 60)
    print("🎮 交互式探索")
    print("=" * 60)
    
    print("\n💡 探索选项:")
    print("  1. 查看随机记录样本")
    print("  2. 搜索特定内容")
    print("  3. 分析数据质量")
    print("  4. 查看向量相似度示例")
    
    # 演示随机记录
    import random
    df = search_system.data
    
    print(f"\n🎲 随机记录样本 (5条):")
    print("-" * 60)
    
    random_indices = random.sample(range(len(df)), min(5, len(df)))
    for idx in random_indices:
        record = df.iloc[idx]
        print(f"\n📌 记录 {idx}:")
        print(f"   内容: {record[search_system.content_column][:120]}...")
        
        # 显示清洗信息
        cleaned_cols = [col for col in df.columns if col.startswith('清洗后_')]
        for col in cleaned_cols:
            if not pd.isna(record[col]) and record[col]:
                print(f"   {col}: {record[col][:50]}")
    
    # 向量相似度示例
    print(f"\n📐 向量相似度示例:")
    print("-" * 60)
    
    # 选择两个相似记录
    sample_records = df.sample(2)
    
    for i, (idx, record) in enumerate(sample_records.iterrows()):
        print(f"\n   示例{i+1}:")
        print(f"     内容: {record[search_system.content_column][:80]}...")
    
    # 计算它们的相似度
    idx1, idx2 = sample_records.index[0], sample_records.index[1]
    if idx1 < len(search_system.embeddings) and idx2 < len(search_system.embeddings):
        from sklearn.metrics.pairwise import cosine_similarity
        
        vec1 = search_system.embeddings[idx1].reshape(1, -1)
        vec2 = search_system.embeddings[idx2].reshape(1, -1)
        similarity = cosine_similarity(vec1, vec2)[0][0]
        
        print(f"\n   🔗 向量相似度: {similarity:.4f}")
        if similarity > 0.7:
            print("   💡 高度相似")
        elif similarity > 0.4:
            print("   💡 中等相似") 
        else:
            print("   💡 低度相似")

def main():
    """主函数"""
    
    print("🚀 向量数据库查看工具启动")
    print("=" * 60)
    
    # 执行各种查看功能
    view_vector_database()
    search_and_view_records()
    analyze_data_patterns()
    interactive_exploration()
    
    print("\n" + "=" * 60)
    print("✅ 查看完成！")
    print("💡 您已经全面了解了向量数据库的结构和内容")
    print("🔍 可以使用搜索功能进一步探索特定内容")

if __name__ == "__main__":
    main()