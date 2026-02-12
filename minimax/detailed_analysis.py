import pandas as pd
import json
from collections import Counter
import re

# 读取Excel文件
file_path = 'user_input_files/原料药CDE260116（19284）.xlsx'
df = pd.read_excel(file_path, sheet_name=0)

print("="*80)
print("CDE原料药数据详细分析")
print("="*80)

# 1. 基本统计
print("\n【1. 基本统计】")
print(f"总记录数: {len(df):,}")
print(f"唯一品种数: {df['品种名称'].nunique():,}")
print(f"唯一企业数: {df['企业名称'].nunique():,}")
print(f"唯一登记号数: {df['登记号'].nunique():,}")

# 2. 审批结果分布
print("\n【2. 审批结果分布】")
approval_dist = df['与制剂共同审评审批结果'].value_counts()
print(approval_dist)
print(f"审批结果A占比: {approval_dist.get('A', 0) / len(df) * 100:.2f}%")
print(f"审批结果I占比: {approval_dist.get('I', 0) / len(df) * 100:.2f}%")

# 3. Top 20 品种名称
print("\n【3. Top 20 品种名称】")
top_drugs = df['品种名称'].value_counts().head(20)
for idx, (drug, count) in enumerate(top_drugs.items(), 1):
    print(f"{idx:2d}. {drug:30s} - {count:4d} 条记录")

# 4. Top 20 企业
print("\n【4. Top 20 企业】")
top_companies = df['企业名称'].value_counts().head(20)
for idx, (company, count) in enumerate(top_companies.items(), 1):
    print(f"{idx:2d}. {company:40s} - {count:4d} 条记录")

# 5. 产品来源分布
print("\n【5. 产品来源分布】")
source_dist = df['产品来源'].value_counts()
for source, count in source_dist.items():
    print(f"{source}: {count:,} ({count/len(df)*100:.2f}%)")

# 6. 地区分布（提取省份）
print("\n【6. 地区分布】")
def extract_province(address):
    if pd.isna(address):
        return "未知"
    # 提取省份或直辖市
    patterns = [
        r'^(北京|上海|天津|重庆)',
        r'^(.{2,3}?省)',
        r'^(.{2,3}?自治区)',
        r'^(内蒙古|广西|西藏|宁夏|新疆)',
    ]
    for pattern in patterns:
        match = re.search(pattern, str(address))
        if match:
            return match.group(1)
    return "其他"

df['省份'] = df['企业地址'].apply(extract_province)
province_dist = df['省份'].value_counts().head(20)
print("Top 20 省份/地区:")
for idx, (province, count) in enumerate(province_dist.items(), 1):
    print(f"{idx:2d}. {province:15s} - {count:5d} ({count/len(df)*100:.2f}%)")

# 7. 时间趋势分析
print("\n【7. 时间趋势分析】")
df['更新日期_parsed'] = pd.to_datetime(df['更新日期'], errors='coerce')
df['年份'] = df['更新日期_parsed'].dt.year
df['月份'] = df['更新日期_parsed'].dt.to_period('M')

year_dist = df['年份'].value_counts().sort_index()
print("按年份分布:")
for year, count in year_dist.items():
    if pd.notna(year):
        print(f"{int(year)}: {count:,}")

# 保存详细分析结果
analysis_results = {
    "total_records": int(len(df)),
    "unique_drugs": int(df['品种名称'].nunique()),
    "unique_companies": int(df['企业名称'].nunique()),
    "approval_distribution": approval_dist.to_dict(),
    "top_20_drugs": top_drugs.to_dict(),
    "top_20_companies": top_companies.to_dict(),
    "source_distribution": source_dist.to_dict(),
    "top_20_provinces": province_dist.to_dict(),
    "year_distribution": {str(k): int(v) for k, v in year_dist.items() if pd.notna(k)}
}

with open('analysis_results.json', 'w', encoding='utf-8') as f:
    json.dump(analysis_results, f, ensure_ascii=False, indent=2)

# 保存处理后的数据
df.to_csv('processed_data.csv', index=False, encoding='utf-8-sig')

print("\n" + "="*80)
print("分析完成！结果已保存到 analysis_results.json 和 processed_data.csv")
print("="*80)
