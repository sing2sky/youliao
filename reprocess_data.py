import pandas as pd
import numpy as np

# 读取清洗后的数据
cleaned_file = '原料药备案260107_cleaned.csv'
df = pd.read_csv(cleaned_file, encoding='utf-8-sig')

print("=== 原始数据信息 ===")
print(f"数据形状: {df.shape}")
print(f"原始列名: {df.columns.tolist()}")
print("\n前10行数据:")
print(df.head(10))

# 根据用户提供的表头重新处理数据
print("\n=== 根据表头重新处理数据 ===")

# 定义目标表头
target_columns = ['药品名称', '生产企业', '国药准字', '申请日期', '变更内容']

# 创建新的DataFrame
new_df = pd.DataFrame(columns=target_columns)

# 尝试从原始数据中提取信息
print("开始提取和映射数据...")

# 这里需要根据实际数据结构进行映射
# 由于原始列名混乱，需要分析数据内容来确定如何映射

# 分析原始数据的每一列内容
for i, col in enumerate(df.columns):
    print(f"\n列 {i} ({col}) 的内容样本:")
    # 显示该列的非空值样本
    non_empty_values = df[col].dropna().unique()[:5]
    for val in non_empty_values:
        print(f"  - {val}")

# 基于分析结果进行映射
# 这里需要根据实际数据内容调整映射逻辑
print("\n映射数据到目标列...")

# 示例映射逻辑（需要根据实际数据调整）
# 假设：
# 列0可能包含药品名称
# 列1可能包含生产企业
# 列2可能包含国药准字
# 列3可能包含申请日期
# 列4可能包含变更内容

# 尝试不同的映射方案
mapping_options = [
    {0: '药品名称', 1: '生产企业', 2: '国药准字', 3: '申请日期', 4: '变更内容'},
    {0: '药品名称', 2: '生产企业', 1: '国药准字', 3: '申请日期', 4: '变更内容'},
    {1: '药品名称', 0: '生产企业', 2: '国药准字', 3: '申请日期', 4: '变更内容'}
]

# 评估每个映射方案
for i, mapping in enumerate(mapping_options):
    print(f"\n方案 {i+1} 映射结果:")
    temp_df = pd.DataFrame(columns=target_columns)
    for old_col, new_col in mapping.items():
        if old_col < len(df.columns):
            temp_df[new_col] = df.iloc[:, old_col]
    # 显示前5行
    print(temp_df.head())
    # 计算非空值数量
    non_empty_counts = temp_df.notna().sum()
    print("非空值数量:")
    print(non_empty_counts)

# 选择最佳映射方案（这里默认选择方案1，实际需要根据数据调整）
best_mapping = mapping_options[0]

# 应用最佳映射
for old_col, new_col in best_mapping.items():
    if old_col < len(df.columns):
        new_df[new_col] = df.iloc[:, old_col]

# 清理数据
print("\n=== 清理新数据 ===")

# 1. 去除空值行
new_df = new_df.dropna(subset=['药品名称', '生产企业', '申请日期'], how='all')
print(f"去除空值行后的数据形状: {new_df.shape}")

# 2. 清理字符串
for col in target_columns:
    if col in new_df.columns:
        new_df[col] = new_df[col].astype(str).str.strip()
        new_df[col] = new_df[col].replace('nan', '')
        new_df[col] = new_df[col].replace('None', '')

# 3. 标准化日期格式
try:
    new_df['申请日期'] = pd.to_datetime(new_df['申请日期'], errors='coerce')
    print("日期格式已标准化")
except Exception as e:
    print(f"日期标准化失败: {e}")

# 查看处理后的数据
print("\n=== 处理后的数据 ===")
print(f"数据形状: {new_df.shape}")
print("前10行数据:")
print(new_df.head(10))

print("\n各列非空值数量:")
print(new_df.notna().sum())

# 保存最终数据
final_file = '原料药备案260107_final.csv'
new_df.to_csv(final_file, index=False, encoding='utf-8-sig')
print(f"\n最终数据已保存到: {final_file}")

# 检查文件大小
import os
file_size = os.path.getsize(final_file)
print(f"文件大小: {file_size} 字节 ({file_size / 1024 / 1024:.2f} MB)")

print("\n=== 数据处理完成 ===")
