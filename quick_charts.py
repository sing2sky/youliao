import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from collections import Counter
import pickle
import re

# 使用基本字体避免中文问题
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def create_quick_charts():
    """快速创建图表"""
    
    print("🚀 快速图表生成器")
    print("=" * 50)
    
    # 加载数据
    try:
        with open('filing_simple_data.pkl', 'rb') as f:
            saved_data = pickle.load(f)
        
        df = saved_data['data']
        content_column = saved_data.get('content_column', '变更内容')
        
        print(f"✅ 数据加载成功: {len(df)} 条记录")
        
    except Exception as e:
        print(f"❌ 加载失败: {e}")
        return
    
    # 1. 供应商分布图表
    print("\n1. 生成供应商分布图表...")
    suppliers = []
    for idx, row in df.iterrows():
        if '清洗后_新厂家' in row and not pd.isna(row['清洗后_新厂家']):
            supplier_text = str(row['清洗后_新厂家'])
            extracted = extract_suppliers(supplier_text)
            suppliers.extend(extracted)
        
        content = str(row[content_column])
        extracted = extract_suppliers(content)
        suppliers.extend(extracted)
    
    supplier_counter = Counter(suppliers)
    top_suppliers = supplier_counter.most_common(10)
    
    plt.figure(figsize=(10, 6))
    suppliers_en = [f"S{i+1}" for i in range(len(top_suppliers))]
    counts = [count for _, count in top_suppliers]
    
    plt.bar(suppliers_en, counts, color='skyblue')
    plt.xlabel('Suppliers (S1-S10)')
    plt.ylabel('Count')
    plt.title('Top 10 Suppliers Distribution')
    
    for i, count in enumerate(counts):
        plt.text(i, count + 10, str(count), ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig('quick_suppliers.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    print("供应商排名:")
    for i, (supplier, count) in enumerate(top_suppliers, 1):
        print(f"  {i}. {supplier}: {count} 次")
    
    # 2. 变更类型图表
    print("\n2. 生成变更类型图表...")
    if '清洗后_变更类型' in df.columns:
        change_types = df['清洗后_变更类型'].dropna()
        change_counter = Counter(change_types)
        
        plt.figure(figsize=(8, 6))
        labels = ['Add', 'Replace', 'Other']
        sizes = [change_counter.get('增加', 0), change_counter.get('替换', 0), 
                len(change_types) - change_counter.get('增加', 0) - change_counter.get('替换', 0)]
        
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
        plt.title('Change Type Distribution')
        plt.tight_layout()
        plt.savefig('quick_change_types.png', dpi=150, bbox_inches='tight')
        plt.close()
        
        print("变更类型分布:")
        total = sum(change_counter.values())
        for change_type, count in change_counter.most_common():
            pct = count / total * 100
            print(f"  {change_type}: {count} 次 ({pct:.1f}%)")
    
    # 3. 文本长度分布
    print("\n3. 生成文本长度图表...")
    text_lengths = df[content_column].astype(str).str.len()
    
    plt.figure(figsize=(10, 6))
    plt.hist(text_lengths, bins=20, color='lightgreen', alpha=0.7, edgecolor='black')
    plt.xlabel('Text Length (Characters)')
    plt.ylabel('Frequency')
    plt.title('Text Length Distribution')
    plt.grid(True, alpha=0.3)
    
    # 添加统计信息
    stats_text = f'''Statistics:
Mean: {text_lengths.mean():.1f}
Median: {text_lengths.median():.1f}
Std: {text_lengths.std():.1f}
Min: {text_lengths.min()}
Max: {text_lengths.max()}'''
    
    plt.text(0.7, 0.9, stats_text, transform=plt.gca().transAxes, fontsize=9,
            verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    plt.savefig('quick_text_length.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    print("文本长度统计:")
    print(f"  平均长度: {text_lengths.mean():.1f} 字符")
    print(f"  中位数: {text_lengths.median():.1f} 字符")
    print(f"  标准差: {text_lengths.std():.1f} 字符")
    
    # 4. 模式分析图表
    print("\n4. 生成模式分析图表...")
    patterns = [
        (r'同意.*增加', 'Add Record'),
        (r'同意.*变更为', 'Change Record'),
        (r'原料药.*供应商', 'Supplier Record'),
        (r'注射液', 'Injection'),
        (r'胶囊', 'Capsule')
    ]
    
    pattern_counts = {}
    for pattern, pattern_name in patterns:
        count = df[content_column].str.contains(pattern, na=False).sum()
        pattern_counts[pattern_name] = count
    
    plt.figure(figsize=(10, 6))
    pattern_names = list(pattern_counts.keys())
    counts = list(pattern_counts.values())
    
    bars = plt.bar(pattern_names, counts, color='lightblue')
    plt.xlabel('Record Patterns')
    plt.ylabel('Count')
    plt.title('Common Record Patterns')
    plt.xticks(rotation=45)
    
    for bar, count in zip(bars, counts):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50,
                f'{count}', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig('quick_patterns.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    print("备案模式统计:")
    pattern_names_cn = ['新增备案', '变更备案', '供应商备案', '注射液相关', '胶囊相关']
    for i, (pattern_en, count) in enumerate(pattern_counts.items()):
        print(f"  {pattern_names_cn[i]}: {count} 次")
    
    # 5. 创建综合仪表板
    print("\n5. 生成综合仪表板...")
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
    
    # 供应商分布
    ax1.bar(suppliers_en, counts, color='skyblue')
    ax1.set_title('Suppliers')
    ax1.set_ylabel('Count')
    for i, count in enumerate(counts):
        ax1.text(i, count + 5, str(count), ha='center', va='bottom', fontsize=8)
    
    # 变更类型
    ax2.pie(sizes, labels=labels, autopct='%1.0f%%', startangle=90)
    ax2.set_title('Change Types')
    
    # 文本长度
    ax3.hist(text_lengths, bins=20, color='lightgreen', alpha=0.7, edgecolor='black')
    ax3.set_title('Text Length')
    ax3.set_xlabel('Characters')
    ax3.set_ylabel('Frequency')
    ax3.grid(True, alpha=0.3)
    
    # 模式分析
    ax4.bar(pattern_names, counts, color='lightcoral')
    ax4.set_title('Patterns')
    ax4.set_ylabel('Count')
    ax4.tick_params(axis='x', rotation=45)
    for i, count in enumerate(counts):
        ax4.text(i, count + 30, str(count), ha='center', va='bottom', fontsize=8)
    
    plt.tight_layout()
    plt.savefig('quick_dashboard.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    print("\n" + "="*50)
    print("✅ 快速图表生成完成！")
    print("📁 生成的图表文件:")
    print("   - quick_suppliers.png (供应商分布)")
    print("   - quick_change_types.png (变更类型)")
    print("   - quick_text_length.png (文本长度)")
    print("   - quick_patterns.png (模式分析)")
    print("   - quick_dashboard.png (综合仪表板)")
    print("="*50)
    
    # 生成简要报告
    generate_quick_report(df, top_suppliers, change_counter, text_lengths, pattern_counts)

def extract_suppliers(text):
    """从文本中提取供应商名称"""
    patterns = [
        r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团))',
        r'"([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团))"',
    ]
    
    suppliers = []
    for pattern in patterns:
        matches = re.findall(pattern, text)
        suppliers.extend(matches)
    
    return list(set(suppliers))

def generate_quick_report(df, suppliers, change_types, text_lengths, patterns):
    """生成简要报告"""
    
    report = f"""
# 原料药备案数据快速分析报告

## 数据概览
- 记录总数: {len(df):,} 条
- 分析时间: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}

## 主要发现

### 1. 供应商分析
前10名供应商:
"""
    
    for i, (supplier, count) in enumerate(suppliers[:10], 1):
        report += f"{i}. {supplier}: {count} 次\n"
    
    report += """
### 2. 变更类型分布
"""
    
    if change_types:
        total = sum(change_types.values())
        for change_type, count in change_types.most_common():
            pct = count / total * 100
            report += f"- {change_type}: {count} 次 ({pct:.1f}%)\n"
    
    report += f"""
### 3. 文本特征
- 平均长度: {text_lengths.mean():.1f} 字符
- 中位数: {text_lengths.median():.1f} 字符  
- 长度范围: {text_lengths.min()} - {text_lengths.max()} 字符

### 4. 备案模式
"""
    
    pattern_names_cn = ['新增备案', '变更备案', '供应商备案', '注射液相关', '胶囊相关']
    for i, (pattern_en, count) in enumerate(patterns.items()):
        report += f"- {pattern_names_cn[i]}: {count} 次\n"
    
    report += """
## 结论
基于36,416条备案记录的分析，提供了供应商分布、变更类型、文本特征等多维度视角。
"""
    
    with open('quick_analysis_report.md', 'w', encoding='utf-8') as f:
        f.write(report)
    
    print("📄 分析报告已保存: quick_analysis_report.md")

if __name__ == "__main__":
    create_quick_charts()