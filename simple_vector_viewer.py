import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from collections import Counter
import re

def simple_view_vector_db():
    """简单查看向量数据库"""
    
    print("🔍 向量数据库简单查看工具")
    print("=" * 60)
    
    # 直接加载保存的数据文件
    data_file = 'filing_simple_data.pkl'
    
    if not Path(data_file).exists():
        print("❌ 数据文件不存在，请先运行向量搜索系统")
        return
    
    print("📂 正在加载数据文件...")
    
    try:
        with open(data_file, 'rb') as f:
            saved_data = pickle.load(f)
        
        df = saved_data['data']
        embeddings = saved_data['embeddings']
        content_column = saved_data.get('content_column', '变更内容')
        
        print("✅ 数据加载成功")
        
    except Exception as e:
        print(f"❌ 加载失败: {e}")
        return
    
    # 基本信息
    print(f"\n📊 数据库基本信息:")
    print(f"   记录数量: {len(df):,} 条")
    print(f"   向量维度: {embeddings.shape[1]} 维")
    print(f"   向量数量: {embeddings.shape[0]:,} 个")
    print(f"   内容列名: {content_column}")
    
    # 显示列信息
    print(f"\n📄 数据列 ({len(df.columns)} 列):")
    for i, col in enumerate(df.columns):
        print(f"   {i+1:2d}. {col}")
    
    # 显示样本记录
    print(f"\n📝 样本记录 (前3条):")
    print("-" * 80)
    
    for i in range(min(3, len(df))):
        record = df.iloc[i]
        print(f"\n📌 记录 {i+1}:")
        print(f"   原始内容: {record[content_column][:120]}...")
        
        # 显示清洗后的字段
        cleaned_cols = [col for col in df.columns if col.startswith('清洗后_')]
        for col in cleaned_cols:
            if col in record and not pd.isna(record[col]) and record[col]:
                print(f"   {col}: {record[col]}")
    
    # 向量信息
    print(f"\n🧮 向量数据信息:")
    print(f"   形状: {embeddings.shape}")
    print(f"   数据类型: {embeddings.dtype}")
    print(f"   值范围: [{embeddings.min():.4f}, {embeddings.max():.4f}]")
    
    # 显示向量样本
    print(f"\n🔢 向量样本 (前3个向量的前5个维度):")
    for i in range(min(3, len(embeddings))):
        vector_sample = embeddings[i][:5]
        print(f"   向量{i+1}: [{', '.join(f'{v:.4f}' for v in vector_sample)}...]")
    
    # 数据质量分析
    print(f"\n📈 数据质量分析:")
    
    # 文本长度
    if content_column in df.columns:
        text_lengths = df[content_column].astype(str).str.len()
        print(f"   文本平均长度: {text_lengths.mean():.1f} 字符")
        print(f"   文本长度范围: {text_lengths.min()} - {text_lengths.max()} 字符")
    
    # 缺失值
    missing_stats = df.isnull().sum()
    missing_cols = [(col, count) for col, count in missing_stats.items() if count > 0]
    
    if missing_cols:
        print(f"   缺失值列: {len(missing_cols)} 个")
        for col, count in missing_cols[:3]:  # 显示前3个
            pct = count / len(df) * 100
            print(f"     {col}: {count} 缺失 ({pct:.1f}%)")
    else:
        print("   无缺失值")
    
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
    print(f"\n🏭 厂家信息统计:")
    
    if '清洗后_新厂家' in df.columns:
        new_factories = df['清洗后_新厂家'].dropna()
        if len(new_factories) > 0:
            # 提取厂家名称
            factory_names = []
            for factory_text in new_factories:
                factories = extract_factories(str(factory_text))
                factory_names.extend(factories)
            
            if factory_names:
                factory_counter = Counter(factory_names)
                print(f"   发现 {len(factory_counter)} 个不同厂家")
                print(f"   出现次数最多的厂家:")
                for factory, count in factory_counter.most_common(5):
                    print(f"     {factory}: {count} 次")
    
    # 文件大小信息
    print(f"\n💾 文件存储信息:")
    
    files = ['智能清洗后的原料药备案260107.csv', 'filing_simple_data.pkl']
    for filename in files:
        filepath = Path(filename)
        if filepath.exists():
            size_mb = filepath.stat().st_size / (1024 * 1024)
            print(f"   {filename}: {size_mb:.2f} MB")

def extract_factories(text):
    """从文本中提取厂家名称"""
    patterns = [
        r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团))',
        r'"([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团))"',
    ]
    
    factories = []
    for pattern in patterns:
        matches = re.findall(pattern, text)
        factories.extend(matches)
    
    return list(set(factories))

def search_records_by_keyword():
    """通过关键词搜索记录"""
    
    # 加载数据
    with open('filing_simple_data.pkl', 'rb') as f:
        saved_data = pickle.load(f)
    
    df = saved_data['data']
    content_column = saved_data.get('content_column', '变更内容')
    
    print(f"\n🔎 关键词搜索")
    print("=" * 60)
    
    keywords = ['天麻素', '浙江诚意', '原料药', '注射液', '供应商']
    
    for keyword in keywords:
        print(f"\n搜索关键词: '{keyword}'")
        print("-" * 40)
        
        # 查找包含关键词的记录
        matches = df[df[content_column].str.contains(keyword, na=False)]
        
        if len(matches) > 0:
            print(f"找到 {len(matches)} 条相关记录")
            
            # 显示前3条
            for i in range(min(3, len(matches))):
                record = matches.iloc[i]
                print(f"\n  记录 {i+1}:")
                content = record[content_column]
                # 高亮显示关键词
                highlighted = content.replace(keyword, f"**{keyword}**")
                print(f"    内容: {highlighted[:100]}...")
                
                # 显示清洗信息
                cleaned_cols = [col for col in df.columns if col.startswith('清洗后_')]
                for col in cleaned_cols:
                    if col in record and not pd.isna(record[col]) and record[col]:
                        print(f"    {col}: {record[col]}")
        else:
            print("  未找到相关记录")

def show_data_patterns():
    """显示数据模式"""
    
    with open('filing_simple_data.pkl', 'rb') as f:
        saved_data = pickle.load(f)
    
    df = saved_data['data']
    content_column = saved_data.get('content_column', '变更内容')
    
    print(f"\n📊 数据模式分析")
    print("=" * 60)
    
    # 常见模式统计
    patterns = [
        (r'同意.*增加', '新增备案'),
        (r'同意.*变更为', '变更备案'),
        (r'原料药.*供应商', '供应商备案'),
        (r'注射液', '注射液相关'),
        (r'片$', '片剂相关'),
        (r'胶囊', '胶囊相关')
    ]
    
    print("\n常见备案模式:")
    for pattern, pattern_name in patterns:
        count = df[content_column].str.contains(pattern, na=False).sum()
        pct = count / len(df) * 100
        print(f"  {pattern_name}: {count} 次 ({pct:.1f}%)")
    
    # 文本长度分布
    if content_column in df.columns:
        text_lengths = df[content_column].astype(str).str.len()
        
        print(f"\n文本长度分布:")
        length_bins = [0, 50, 100, 200, 500, float('inf')]
        bin_labels = ['超短(<50)', '短(50-100)', '中(100-200)', '长(200-500)', '超长(>500)']
        
        for i in range(len(length_bins)-1):
            lower = length_bins[i]
            upper = length_bins[i+1]
            count = ((text_lengths >= lower) & (text_lengths < upper)).sum()
            pct = count / len(df) * 100
            print(f"  {bin_labels[i]}: {count} 条 ({pct:.1f}%)")

def main():
    """主函数"""
    
    print("🚀 向量数据库查看工具")
    print("=" * 60)
    
    # 执行查看功能
    simple_view_vector_db()
    search_records_by_keyword()
    show_data_patterns()
    
    print(f"\n" + "=" * 60)
    print("✅ 查看完成！")
    print("\n💡 使用建议:")
    print("  1. 使用搜索功能查找特定内容")
    print("  2. 关注变更类型和厂家分布")
    print("  3. 分析数据质量模式")
    print("  4. 结合业务需求进行深入分析")

if __name__ == "__main__":
    main()