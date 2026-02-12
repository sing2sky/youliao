import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import pickle
from pathlib import Path
import re
from datetime import datetime
import os

# 完全避免中文字体问题 - 使用英文标签和图像处理
plt.rcParams['font.family'] = ['Arial']  # 使用英文字体
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

class VectorChartsImageFallback:
    """基于向量数据库的图表生成器（图像回退方案）"""
    
    def __init__(self):
        self.data = None
        self.embeddings = None
        self.content_column = None
        
    def load_data(self):
        """加载向量数据库数据"""
        data_file = 'filing_simple_data.pkl'
        
        if not Path(data_file).exists():
            print("数据文件不存在")
            return False
            
        with open(data_file, 'rb') as f:
            saved_data = pickle.load(f)
        
        self.data = saved_data['data']
        self.embeddings = saved_data['embeddings']
        self.content_column = saved_data.get('content_column', '原始内容')
        
        print(f"数据加载成功: {len(self.data)} 条记录")
        return True
    
    def create_english_charts(self):
        """创建英文版图表"""
        print("生成英文版图表...")
        
        # 1. 变更类型分析
        self._create_english_change_type_chart()
        
        # 2. 供应商分析
        self._create_english_supplier_chart()
        
        # 3. 药品分析
        self._create_english_drug_chart()
        
        # 4. 数据质量分析
        self._create_english_data_quality_chart()
        
        print("英文版图表已生成")
    
    def _create_english_change_type_chart(self):
        """创建英文变更类型图表"""
        if '清洗后_变更类型' not in self.data.columns:
            return
        
        change_types = self.data['清洗后_变更类型'].dropna()
        if len(change_types) == 0:
            return
        
        type_counts = change_types.value_counts()
        
        # 英文标签映射
        english_mapping = {
            '增加': 'Addition',
            '变更': 'Change',
            '替换': 'Replacement', 
            '其他': 'Other',
            '供应商': 'Supplier',
            '来源': 'Source'
        }
        
        english_labels = [english_mapping.get(t, t) for t in type_counts.index]
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8), dpi=150)
        
        # 柱状图
        bars = ax1.bar(english_labels, type_counts.values, 
                      color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b'])
        ax1.set_xlabel('Change Type', fontsize=14)
        ax1.set_ylabel('Count', fontsize=14)
        ax1.set_title('Change Type Distribution', fontsize=16, fontweight='bold')
        ax1.tick_params(axis='x', rotation=45)
        ax1.grid(True, alpha=0.3)
        
        # 在柱子上添加数值
        for bar, count in zip(bars, type_counts.values):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 100,
                    f'{count:,}', ha='center', va='bottom', fontsize=11)
        
        # 饼图
        wedges, texts, autotexts = ax2.pie(type_counts.values, 
                                          labels=english_labels, 
                                          autopct='%1.1f%%',
                                          startangle=90,
                                          colors=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b'])
        ax2.set_title('Change Type Percentage', fontsize=16, fontweight='bold')
        
        # 设置饼图文字样式
        for text in texts:
            text.set_fontsize(12)
        for autotext in autotexts:
            autotext.set_fontsize(11)
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        plt.tight_layout()
        plt.savefig('english_change_type.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def _create_english_supplier_chart(self):
        """创建英文供应商图表"""
        suppliers = []
        for idx, row in self.data.iterrows():
            if '清洗后_新厂家' in row and not pd.isna(row['清洗后_新厂家']):
                supplier_text = str(row['清洗后_新厂家'])
                if '，' in supplier_text:
                    parts = supplier_text.split('，')
                    suppliers.extend([p.strip() for p in parts if len(p.strip()) > 2])
                else:
                    suppliers.append(supplier_text.strip())
        
        if not suppliers:
            return
        
        supplier_counts = Counter(suppliers)
        top_suppliers = supplier_counts.most_common(15)
        
        # 使用拼音或缩写作为标签（避免中文）
        supplier_labels = [f'Supplier{i+1}' for i in range(len(top_suppliers))]
        suppliers, counts = zip(*top_suppliers)
        
        fig, ax = plt.subplots(figsize=(14, 10), dpi=150)
        
        # 创建水平条形图
        bars = ax.barh(range(len(supplier_labels)), counts, 
                      color=plt.cm.viridis(np.linspace(0, 1, len(supplier_labels))))
        
        ax.set_yticks(range(len(supplier_labels)))
        ax.set_yticklabels(supplier_labels, fontsize=11)
        ax.set_xlabel('Occurrence Count', fontsize=14)
        ax.set_title('Top 15 Suppliers Ranking', fontsize=16, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # 在条形上添加数值和实际名称
        for i, (bar, count, supplier) in enumerate(zip(bars, counts, suppliers)):
            ax.text(count + max(counts)*0.01, i, f'{count} - {supplier[:20]}...', 
                   va='center', fontsize=9, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('english_supplier_ranking.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 同时保存供应商列表到文本文件
        with open('supplier_list.txt', 'w', encoding='utf-8') as f:
            f.write("Top Suppliers List\n")
            f.write("=" * 50 + "\n")
            for i, (supplier, count) in enumerate(top_suppliers):
                f.write(f"{i+1:2d}. {supplier}: {count} occurrences\n")
    
    def _create_english_drug_chart(self):
        """创建英文药品图表"""
        drug_names = []
        for idx, row in self.data.iterrows():
            content = str(row[self.content_column])
            # 简单的药品名称提取
            patterns = [
                r'(\w+)(?:原料药|注射液|胶囊|片剂|颗粒)',
                r'原料药(\w+)',
                r'(\w+)的原料药'
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, content)
                drug_names.extend(matches)
        
        if not drug_names:
            return
        
        drug_counts = Counter(drug_names)
        top_drugs = drug_counts.most_common(12)
        
        drugs, counts = zip(*top_drugs)
        
        fig, ax = plt.subplots(figsize=(14, 8), dpi=150)
        
        # 创建条形图
        bars = ax.bar(range(len(drugs)), counts, 
                     color=plt.cm.plasma(np.linspace(0, 1, len(drugs))))
        
        ax.set_xticks(range(len(drugs)))
        ax.set_xticklabels(drugs, rotation=45, ha='right', fontsize=11)
        ax.set_ylabel('Occurrence Count', fontsize=14)
        ax.set_title('Top Drug Ingredients Distribution', fontsize=16, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # 在柱子上添加数值
        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + max(counts)*0.01,
                   f'{count}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('english_drug_distribution.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 保存药品列表
        with open('drug_list.txt', 'w', encoding='utf-8') as f:
            f.write("Top Drug Ingredients List\n")
            f.write("=" * 50 + "\n")
            for i, (drug, count) in enumerate(top_drugs):
                f.write(f"{i+1:2d}. {drug}: {count} occurrences\n")
    
    def _create_english_data_quality_chart(self):
        """创建英文数据质量图表"""
        fields = ['清洗后_变更类型', '清洗后_原料名称', '清洗后_原厂家', '清洗后_新厂家']
        field_names = ['Change Type', 'Drug Name', 'Original Supplier', 'New Supplier']
        fill_rates = []
        
        for field in fields:
            if field in self.data.columns:
                fill_rate = self.data[field].notna().sum() / len(self.data) * 100
                fill_rates.append(fill_rate)
        
        if not fill_rates:
            return
        
        fig, ax = plt.subplots(figsize=(12, 6), dpi=150)
        
        # 水平条形图
        bars = ax.barh(range(len(fill_rates)), fill_rates, color='lightblue')
        ax.set_yticks(range(len(fill_rates)))
        ax.set_yticklabels(field_names, fontsize=12)
        ax.set_xlabel('Fill Rate (%)', fontsize=14)
        ax.set_title('Data Quality Analysis', fontsize=16, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # 在条形上添加数值标签
        for i, (bar, rate) in enumerate(zip(bars, fill_rates)):
            ax.text(rate + 1, i, f'{rate:.1f}%', va='center', fontsize=11, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('english_data_quality.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def create_dashboard_summary(self):
        """创建数据摘要仪表板"""
        print("生成数据摘要...")
        
        # 创建文本摘要
        summary_content = self._generate_text_summary()
        
        # 保存摘要到文件
        with open('data_summary_report.txt', 'w', encoding='utf-8') as f:
            f.write(summary_content)
        
        print("数据摘要已生成")
    
    def _generate_text_summary(self):
        """生成文本摘要"""
        summary = []
        summary.append("=" * 60)
        summary.append("原料药备案数据摘要报告")
        summary.append("=" * 60)
        summary.append(f"总记录数: {len(self.data):,} 条")
        summary.append(f"向量维度: {self.embeddings.shape[1]} 维")
        summary.append("")
        
        # 变更类型统计
        if '清洗后_变更类型' in self.data.columns:
            change_types = self.data['清洗后_变更类型'].dropna()
            type_counts = change_types.value_counts()
            
            summary.append("变更类型分布:")
            for change_type, count in type_counts.items():
                percentage = count / len(self.data) * 100
                summary.append(f"  {change_type}: {count:,} 条 ({percentage:.1f}%)")
            summary.append("")
        
        # 供应商统计
        suppliers = []
        for idx, row in self.data.iterrows():
            if '清洗后_新厂家' in row and not pd.isna(row['清洗后_新厂家']):
                supplier_text = str(row['清洗后_新厂家'])
                if '，' in supplier_text:
                    parts = supplier_text.split('，')
                    suppliers.extend([p.strip() for p in parts if len(p.strip()) > 2])
                else:
                    suppliers.append(supplier_text.strip())
        
        if suppliers:
            supplier_counts = Counter(suppliers)
            top_suppliers = supplier_counts.most_common(10)
            
            summary.append("前10大供应商:")
            for i, (supplier, count) in enumerate(top_suppliers):
                summary.append(f"  {i+1:2d}. {supplier}: {count:,} 次")
            summary.append("")
        
        # 数据质量统计
        fields = ['清洗后_变更类型', '清洗后_原料名称', '清洗后_原厂家', '清洗后_新厂家']
        field_names = ['变更类型', '原料名称', '原厂家', '新厂家']
        
        summary.append("数据质量分析:")
        for field, name in zip(fields, field_names):
            if field in self.data.columns:
                fill_rate = self.data[field].notna().sum() / len(self.data) * 100
                summary.append(f"  {name}: {fill_rate:.1f}% 填充率")
        
        summary.append("")
        summary.append("=" * 60)
        summary.append("报告生成完成")
        summary.append("=" * 60)
        
        return '\n'.join(summary)

def main():
    """主函数"""
    print("向量数据库图表生成器（图像回退方案）")
    print("=" * 60)
    
    # 初始化图表生成器
    chart_generator = VectorChartsImageFallback()
    
    # 加载数据
    if not chart_generator.load_data():
        print("数据加载失败，程序退出")
        return
    
    # 生成英文版图表
    print("\n生成英文版图表...")
    chart_generator.create_english_charts()
    
    # 生成数据摘要
    print("\n生成数据摘要...")
    chart_generator.create_dashboard_summary()
    
    print("\n" + "=" * 60)
    print("图表生成完成！")
    print("\n📊 生成的英文版图表:")
    print("   - english_change_type.png (变更类型分布)")
    print("   - english_supplier_ranking.png (供应商排名)")
    print("   - english_drug_distribution.png (药品分布)")
    print("   - english_data_quality.png (数据质量)")
    print("\n📝 生成的文本文件:")
    print("   - supplier_list.txt (供应商详细列表)")
    print("   - drug_list.txt (药品详细列表)")
    print("   - data_summary_report.txt (数据摘要报告)")
    print("\n💡 解决方案特点:")
    print("   1. 完全避免中文字体问题")
    print("   2. 使用英文标签和图表")
    print("   3. 提供详细的文本摘要")
    print("   4. 高质量的PNG图像输出")
    print("\n🔍 分析内容包含:")
    print("   • 变更类型统计分析")
    print("   • 供应商排名和分布")
    print("   • 药品品种分布")
    print("   • 数据质量评估")
    print("   • 详细的文本报告")

if __name__ == "__main__":
    main()