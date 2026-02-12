import pandas as pd
import re

# 读取分析后的数据
try:
    df = pd.read_csv('D:\\youliaotest\\原料药备案260107_analyzed.csv', encoding='GBK')
except UnicodeDecodeError:
    try:
        df = pd.read_csv('D:\\youliaotest\\原料药备案260107_analyzed.csv', encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv('D:\\youliaotest\\原料药备案260107_analyzed.csv', encoding='GB2312')

# 定义模板模式
template_patterns = {
    # 模式1: "同意原料药[药品名]的原料药来源变更为：[厂家名]"
    'pattern1': r'同意原料药([^的]+)的原料药来源变更为：([^。]+)',
    
    # 模式2: "同意[药品名]的原料药来源由[原厂家]变更为：[新厂家]"
    'pattern2': r'同意([^的]+)的原料药来源由([^变]+)变更为：([^。]+)',
    
    # 模式3: "同意[药品名]的原料药供应商厂家由[原厂家]变更为[新厂家]"
    'pattern3': r'同意([^的]+)的原料药供应商厂家由([^变]+)变更为([^。]+)',
    
    # 模式4: "新增本品原料药供应商：[厂家名]"
    'pattern4': r'新增本品原料药供应商：([^。]+)',
    
    # 模式5: "增加[厂家名]为[药品名]原料药生产厂家"
    'pattern5': r'增加([^为]+)为([^原料药]+)原料药生产厂家',
    
    # 模式6: "同意增加[厂家名]为[药品名]的原料药供应商"
    'pattern6': r'同意增加([^为]+)为([^的]+)的原料药供应商',
    
    # 模式7: "进口原料药[药品名]的注册代理机构申请变更为：[厂家名]"
    'pattern7': r'进口原料药([^的]+)的注册代理机构申请变更为：([^。]+)',
    
    # 模式8: "同意原料药[药品名]的原料药来源变更为：[厂家名]"
    'pattern8': r'同意原料药([^的]+)的原料药来源变更为：([^。]+)',
    
    # 模式9: "变更原料药生产企业的企业名称"
    'pattern9': r'变更原料药生产企业的企业名称',
    
    # 模式10: "在原料标签中添加[内容]"
    'pattern10': r'在原料标签中添加([^。]+)',
}

# 分析模板匹配情况
def analyze_templates():
    results = []
    
    for idx, row in df.iterrows():
        content = str(row['变更内容'])
        matched_patterns = []
        
        for pattern_name, pattern in template_patterns.items():
            match = re.search(pattern, content)
            if match:
                matched_patterns.append({
                    'pattern': pattern_name,
                    'groups': match.groups(),
                    'match_text': match.group(0)
                })
        
        results.append({
            'index': idx,
            'content': content,
            'matched_patterns': matched_patterns,
            'pattern_count': len(matched_patterns)
        })
    
    return results

# 执行分析
analysis_results = analyze_templates()

# 统计模板匹配情况
pattern_counts = {}
total_matches = 0

for result in analysis_results:
    for match in result['matched_patterns']:
        pattern_name = match['pattern']
        pattern_counts[pattern_name] = pattern_counts.get(pattern_name, 0) + 1
        total_matches += 1

# 输出统计结果
print("=== 模板模式匹配统计 ===")
print(f"总记录数: {len(df)}")
print(f"匹配到模板的记录数: {len([r for r in analysis_results if r['pattern_count'] > 0])}")
print(f"总匹配次数: {total_matches}")
print()

print("=== 各模板匹配次数 ===")
for pattern_name, count in sorted(pattern_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"{pattern_name}: {count} 次")

print()
print("=== 前10个匹配示例 ===")
matched_examples = [r for r in analysis_results if r['pattern_count'] > 0][:10]

for example in matched_examples:
    print(f"\n索引: {example['index']}")
    print(f"内容: {example['content'][:100]}...")
    print(f"匹配模式数: {example['pattern_count']}")
    for match in example['matched_patterns']:
        print(f"  - {match['pattern']}: {match['match_text']}")
        print(f"    分组: {match['groups']}")

# 分析未匹配的记录
unmatched_records = [r for r in analysis_results if r['pattern_count'] == 0]
print(f"\n=== 未匹配模板的记录数: {len(unmatched_records)} ===")

if len(unmatched_records) > 0:
    print("前5个未匹配示例:")
    for i, record in enumerate(unmatched_records[:5]):
        print(f"{i+1}. {record['content'][:100]}...")

# 分析变更类型的分布
print(f"\n=== 变更类型分布 ===")
print(df['变更类型'].value_counts())

# 分析原料厂家提取情况
print(f"\n=== 原料厂家提取情况 ===")
print(f"原料厂家列非空记录数: {df['原料'].notna().sum()}")
print(f"原料厂家列空记录数: {df['原料'].isna().sum()}")

# 分析生产企业提取情况
print(f"\n=== 生产企业提取情况 ===")
print(f"生产企业列非空记录数: {df['生产企业'].notna().sum()}")
print(f"生产企业列空记录数: {df['生产企业'].isna().sum()}")