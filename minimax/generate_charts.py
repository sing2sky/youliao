import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import json
import warnings

def setup_matplotlib_for_plotting():
    """
    Setup matplotlib and seaborn for plotting with proper configuration.
    Call this function before creating any plots to ensure proper rendering.
    """
    warnings.filterwarnings('default')
    plt.switch_backend("Agg")
    plt.style.use("seaborn-v0_8")
    sns.set_palette("husl")
    plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "WenQuanYi Zen Hei", "PingFang SC", "Arial Unicode MS", "Hiragino Sans GB"]
    plt.rcParams["axes.unicode_minus"] = False

# 设置matplotlib
setup_matplotlib_for_plotting()

# 读取处理后的数据
df = pd.read_csv('processed_data.csv')
with open('analysis_results.json', 'r', encoding='utf-8') as f:
    results = json.load(f)

# 创建图表目录
import os
os.makedirs('charts', exist_ok=True)

print("正在生成可视化图表...")

# 1. 审批结果分布饼图
print("1. 生成审批结果分布图...")
fig, ax = plt.subplots(figsize=(10, 8))
approval_data = results['approval_distribution']
colors = ['#66c2a5', '#fc8d62']
explode = (0.05, 0)
wedges, texts, autotexts = ax.pie(approval_data.values(),
                                    labels=approval_data.keys(),
                                    autopct='%1.1f%%',
                                    startangle=90,
                                    colors=colors,
                                    explode=explode,
                                    textprops={'fontsize': 14})
ax.set_title('审批结果分布', fontsize=18, fontweight='bold', pad=20)
for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontweight('bold')
    autotext.set_fontsize(12)
plt.tight_layout()
plt.savefig('charts/approval_distribution.png', dpi=300, bbox_inches='tight')
plt.close()

# 2. Top 15 品种名称条形图
print("2. 生成Top 15品种名称图...")
fig, ax = plt.subplots(figsize=(12, 8))
top_drugs = dict(list(results['top_20_drugs'].items())[:15])
bars = ax.barh(list(top_drugs.keys())[::-1], list(top_drugs.values())[::-1],
               color='#8da0cb', edgecolor='black', linewidth=0.5)
ax.set_xlabel('登记数量', fontsize=14, fontweight='bold')
ax.set_title('Top 15 原料药品种', fontsize=18, fontweight='bold', pad=20)
ax.grid(axis='x', alpha=0.3, linestyle='--')
# 添加数值标签
for bar in bars:
    width = bar.get_width()
    ax.text(width + 1, bar.get_y() + bar.get_height()/2,
            f'{int(width)}', ha='left', va='center', fontsize=10)
plt.tight_layout()
plt.savefig('charts/top_drugs.png', dpi=300, bbox_inches='tight')
plt.close()

# 3. Top 15 企业条形图
print("3. 生成Top 15企业图...")
fig, ax = plt.subplots(figsize=(12, 10))
top_companies = dict(list(results['top_20_companies'].items())[:15])
bars = ax.barh(list(top_companies.keys())[::-1], list(top_companies.values())[::-1],
               color='#e78ac3', edgecolor='black', linewidth=0.5)
ax.set_xlabel('登记数量', fontsize=14, fontweight='bold')
ax.set_title('Top 15 原料药企业', fontsize=18, fontweight='bold', pad=20)
ax.grid(axis='x', alpha=0.3, linestyle='--')
for bar in bars:
    width = bar.get_width()
    ax.text(width + 2, bar.get_y() + bar.get_height()/2,
            f'{int(width)}', ha='left', va='center', fontsize=10)
plt.tight_layout()
plt.savefig('charts/top_companies.png', dpi=300, bbox_inches='tight')
plt.close()

# 4. 产品来源分布饼图
print("4. 生成产品来源分布图...")
fig, ax = plt.subplots(figsize=(10, 8))
source_data = results['source_distribution']
colors_source = sns.color_palette("Set3", len(source_data))
wedges, texts, autotexts = ax.pie(source_data.values(),
                                    labels=source_data.keys(),
                                    autopct='%1.1f%%',
                                    startangle=45,
                                    colors=colors_source,
                                    textprops={'fontsize': 11})
ax.set_title('产品来源分布', fontsize=18, fontweight='bold', pad=20)
for autotext in autotexts:
    autotext.set_color('black')
    autotext.set_fontweight('bold')
    autotext.set_fontsize(10)
plt.tight_layout()
plt.savefig('charts/source_distribution.png', dpi=300, bbox_inches='tight')
plt.close()

# 5. Top 10 省份条形图
print("5. 生成Top 10省份/地区图...")
fig, ax = plt.subplots(figsize=(12, 8))
provinces = results['top_20_provinces']
# 排除"其他"
provinces_filtered = {k: v for k, v in provinces.items() if k != '其他'}
top_10_provinces = dict(list(provinces_filtered.items())[:10])
bars = ax.barh(list(top_10_provinces.keys())[::-1], list(top_10_provinces.values())[::-1],
               color='#a6d854', edgecolor='black', linewidth=0.5)
ax.set_xlabel('登记数量', fontsize=14, fontweight='bold')
ax.set_title('Top 10 省份/地区分布', fontsize=18, fontweight='bold', pad=20)
ax.grid(axis='x', alpha=0.3, linestyle='--')
for bar in bars:
    width = bar.get_width()
    ax.text(width + 10, bar.get_y() + bar.get_height()/2,
            f'{int(width)}', ha='left', va='center', fontsize=10)
plt.tight_layout()
plt.savefig('charts/top_provinces.png', dpi=300, bbox_inches='tight')
plt.close()

# 6. 年度趋势折线图
print("6. 生成年度趋势图...")
fig, ax = plt.subplots(figsize=(14, 8))
year_data = {int(float(k)): v for k, v in results['year_distribution'].items()}
years = sorted(year_data.keys())
values = [year_data[y] for y in years]
ax.plot(years, values, marker='o', linewidth=3, markersize=10,
        color='#ff7f00', markerfacecolor='#ff7f00', markeredgecolor='black', markeredgewidth=1.5)
ax.fill_between(years, values, alpha=0.3, color='#ff7f00')
ax.set_xlabel('年份', fontsize=14, fontweight='bold')
ax.set_ylabel('登记数量', fontsize=14, fontweight='bold')
ax.set_title('年度登记趋势', fontsize=18, fontweight='bold', pad=20)
ax.grid(True, alpha=0.3, linestyle='--')
# 添加数值标签
for year, value in zip(years, values):
    ax.text(year, value + 100, f'{value:,}', ha='center', va='bottom', fontsize=10, fontweight='bold')
plt.tight_layout()
plt.savefig('charts/year_trend.png', dpi=300, bbox_inches='tight')
plt.close()

# 7. 综合概览仪表盘
print("7. 生成综合概览...")
fig = plt.figure(figsize=(16, 10))
gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)

# 统计数字卡片
ax1 = fig.add_subplot(gs[0, 0])
ax1.axis('off')
ax1.text(0.5, 0.7, '总记录数', ha='center', va='center', fontsize=16, fontweight='bold')
ax1.text(0.5, 0.3, f"{results['total_records']:,}", ha='center', va='center', fontsize=32, fontweight='bold', color='#e41a1c')
ax1.add_patch(plt.Rectangle((0.05, 0.05), 0.9, 0.9, fill=False, edgecolor='#e41a1c', linewidth=3))

ax2 = fig.add_subplot(gs[0, 1])
ax2.axis('off')
ax2.text(0.5, 0.7, '唯一品种数', ha='center', va='center', fontsize=16, fontweight='bold')
ax2.text(0.5, 0.3, f"{results['unique_drugs']:,}", ha='center', va='center', fontsize=32, fontweight='bold', color='#377eb8')
ax2.add_patch(plt.Rectangle((0.05, 0.05), 0.9, 0.9, fill=False, edgecolor='#377eb8', linewidth=3))

ax3 = fig.add_subplot(gs[0, 2])
ax3.axis('off')
ax3.text(0.5, 0.7, '唯一企业数', ha='center', va='center', fontsize=16, fontweight='bold')
ax3.text(0.5, 0.3, f"{results['unique_companies']:,}", ha='center', va='center', fontsize=32, fontweight='bold', color='#4daf4a')
ax3.add_patch(plt.Rectangle((0.05, 0.05), 0.9, 0.9, fill=False, edgecolor='#4daf4a', linewidth=3))

# 审批结果分布
ax4 = fig.add_subplot(gs[1, 0])
approval_data = results['approval_distribution']
colors = ['#66c2a5', '#fc8d62']
ax4.pie(approval_data.values(), labels=approval_data.keys(), autopct='%1.1f%%',
        startangle=90, colors=colors, textprops={'fontsize': 10})
ax4.set_title('审批结果', fontsize=14, fontweight='bold')

# Top 8品种
ax5 = fig.add_subplot(gs[1, 1:])
top_8_drugs = dict(list(results['top_20_drugs'].items())[:8])
bars = ax5.barh(list(top_8_drugs.keys())[::-1], list(top_8_drugs.values())[::-1],
               color='#8da0cb', edgecolor='black', linewidth=0.5)
ax5.set_xlabel('数量', fontsize=11)
ax5.set_title('Top 8 品种', fontsize=14, fontweight='bold')
ax5.grid(axis='x', alpha=0.3, linestyle='--')
for bar in bars:
    width = bar.get_width()
    ax5.text(width + 0.5, bar.get_y() + bar.get_height()/2, f'{int(width)}',
            ha='left', va='center', fontsize=9)

# 产品来源
ax6 = fig.add_subplot(gs[2, 0])
source_data = results['source_distribution']
colors_source = sns.color_palette("Set3", len(source_data))
ax6.pie(source_data.values(), labels=source_data.keys(), autopct='%1.1f%%',
        startangle=45, colors=colors_source, textprops={'fontsize': 8})
ax6.set_title('产品来源', fontsize=14, fontweight='bold')

# 年度趋势
ax7 = fig.add_subplot(gs[2, 1:])
year_data = {int(float(k)): v for k, v in results['year_distribution'].items()}
years = sorted(year_data.keys())
values = [year_data[y] for y in years]
ax7.plot(years, values, marker='o', linewidth=2, markersize=6, color='#ff7f00')
ax7.fill_between(years, values, alpha=0.3, color='#ff7f00')
ax7.set_xlabel('年份', fontsize=11)
ax7.set_ylabel('数量', fontsize=11)
ax7.set_title('年度趋势', fontsize=14, fontweight='bold')
ax7.grid(True, alpha=0.3, linestyle='--')

fig.suptitle('CDE原料药数据综合仪表盘', fontsize=22, fontweight='bold', y=0.98)
plt.savefig('charts/dashboard_overview.png', dpi=300, bbox_inches='tight')
plt.close()

print("\n" + "="*80)
print("所有图表生成完成！")
print("="*80)
print("\n生成的图表：")
print("1. charts/approval_distribution.png - 审批结果分布")
print("2. charts/top_drugs.png - Top 15品种")
print("3. charts/top_companies.png - Top 15企业")
print("4. charts/source_distribution.png - 产品来源分布")
print("5. charts/top_provinces.png - Top 10省份分布")
print("6. charts/year_trend.png - 年度趋势")
print("7. charts/dashboard_overview.png - 综合概览仪表盘")
print("="*80)
