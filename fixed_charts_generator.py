import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import pickle
from pathlib import Path
import re
import matplotlib

# 修复字体设置
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False
plt.rcParams['font.size'] = 10

class FixedChartsGenerator:
    """修复字体问题的图表生成器"""
    
    def __init__(self):
        self.data = None
        self.embeddings = None
        self.content_column = None
        
    def load_data(self):
        """加载数据"""
        data_file = 'filing_simple_data.pkl'
        
        if not Path(data_file).exists():
            print("❌ 数据文件不存在")
            return False
            
        with open(data_file, 'rb') as f:
            saved_data = pickle.load(f)
        
        self.data = saved_data['data']
        self.embeddings = saved_data['embeddings']
        self.content_column = saved_data.get('content_column', '变更内容')
        
        print(f"✅ 数据加载成功: {len(self.data)} 条记录")
        return True
    
    def create_supplier_distribution_chart(self):
        """创建供应商分布图表"""
        print("📊 生成供应商分布图表...")
        
        # 提取供应商信息
        suppliers = []
        for idx, row in self.data.iterrows():
            if '清洗后_新厂家' in row and not pd.isna(row['清洗后_新厂家']):
                supplier_text = str(row['清洗后_新厂家'])
                extracted = self.extract_suppliers(supplier_text)
                suppliers.extend(extracted)
            
            content = str(row[self.content_column])
            extracted = self.extract_suppliers(content)
            suppliers.extend(extracted)
        
        supplier_counter = Counter(suppliers)
        top_suppliers = supplier_counter.most_common(12)
        
        if not top_suppliers:
            print("⚠️ 未找到供应商信息")
            return
        
        # 创建图表 - 简化版本避免中文问题
        plt.figure(figsize=(10, 6))
        
        # 使用英文标签避免字体问题
        suppliers_en = [f"Supplier{i+1}" for i in range(len(top_suppliers))]
        counts = [count for _, count in top_suppliers]
        
        plt.bar(suppliers_en, counts, color='skyblue')
        plt.xlabel('Suppliers')
        plt.ylabel('Count')
        plt.title('Supplier Distribution (Top 12)')
        plt.xticks(rotation=45)
        
        # 添加数值标签
        for i, count in enumerate(counts):
            plt.text(i, count + 10, str(count), ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig('supplier_distribution_fixed.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 同时输出中文信息到控制台
        print("\n供应商排名（中文）:")
        for i, (supplier, count) in enumerate(top_suppliers, 1):
            print(f"{i}. {supplier}: {count} 次")
        
        print("✅ 供应商分布图表已保存")
        return top_suppliers
    
    def create_change_type_chart(self):
        """创建变更类型分布图表"""
        print("📊 生成变更类型分布图表...")
        
        if '清洗后_变更类型' not in self.data.columns:
            print("⚠️ 未找到变更类型字段")
            return
        
        change_types = self.data['清洗后_变更类型'].dropna()
        if len(change_types) == 0:
            print("⚠️ 变更类型数据为空")
            return
        
        change_counter = Counter(change_types)
        
        # 使用英文标签
        plt.figure(figsize=(8, 6))
        
        change_names_en = ['Add', 'Replace', 'Other']
        change_counts = [change_counter.get('增加', 0), change_counter.get('替换', 0), 
                        sum(change_counter.values()) - change_counter.get('增加', 0) - change_counter.get('替换', 0)]
        
        plt.pie(change_counts, labels=change_names_en, autopct='%1.1f%%', startangle=90)
        plt.title('Change Type Distribution')
        
        plt.tight_layout()
        plt.savefig('change_type_distribution_fixed.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 控制台输出中文信息
        print("\n变更类型分布（中文）:")
        total = sum(change_counter.values())
        for change_type, count in change_counter.most_common():
            pct = count / total * 100
            print(f"{change_type}: {count} 次 ({pct:.1f}%)")
        
        print("✅ 变更类型分布图表已保存")
        return change_counter
    
    def create_drug_category_chart(self):
        """创建药品类别分布图表"""
        print("📊 生成药品类别分布图表...")
        
        # 提取药品名称
        drugs = []
        for idx, row in self.data.iterrows():
            if '清洗后_原料名称' in row and not pd.isna(row['清洗后_原料名称']):
                drug_name = str(row['清洗后_原料名称'])
                if len(drug_name) > 2:
                    drugs.append(drug_name)
            
            content = str(row[self.content_column])
            drug_matches = re.findall(r'([一-龥]+(?:素|注射液|片|胶囊|颗粒|口服液))', content)
            drugs.extend(drug_matches)
        
        drug_counter = Counter(drugs)
        top_drugs = drug_counter.most_common(10)
        
        if not top_drugs:
            print("⚠️ 未找到药品信息")
            return
        
        # 创建图表
        plt.figure(figsize=(10, 6))
        
        drugs_en = [f"Drug{i+1}" for i in range(len(top_drugs))]
        counts = [count for _, count in top_drugs]
        
        plt.bar(drugs_en, counts, color='lightcoral')
        plt.xlabel('Drug Categories')
        plt.ylabel('Count')
        plt.title('Drug Category Distribution (Top 10)')
        
        # 添加数值标签
        for i, count in enumerate(counts):
            plt.text(i, count + 5, str(count), ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig('drug_category_distribution_fixed.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 控制台输出中文信息
        print("\n药品出现次数排名（中文）:")
        for i, (drug, count) in enumerate(top_drugs, 1):
            print(f"{i}. {drug}: {count} 次")
        
        print("✅ 药品类别分布图表已保存")
        return top_drugs
    
    def create_text_length_chart(self):
        """创建文本长度分布图表"""
        print("📊 生成文本长度分布图表...")
        
        if self.content_column not in self.data.columns:
            print("⚠️ 未找到内容列")
            return
        
        text_lengths = self.data[self.content_column].astype(str).str.len()
        
        # 创建图表
        plt.figure(figsize=(10, 6))
        
        plt.hist(text_lengths, bins=30, color='lightgreen', alpha=0.7, edgecolor='black')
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
        
        plt.text(0.7, 0.9, stats_text, transform=plt.gca().transAxes, fontsize=10,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        plt.savefig('text_length_distribution_fixed.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("✅ 文本长度分布图表已保存")
        return text_lengths.describe()
    
    def create_pattern_analysis_chart(self):
        """创建模式分析图表"""
        print("📊 生成模式分析图表...")
        
        # 常见模式统计
        patterns = [
            (r'同意.*增加', 'Add Record'),
            (r'同意.*变更为', 'Change Record'),
            (r'原料药.*供应商', 'Supplier Record'),
            (r'注射液', 'Injection Related'),
            (r'胶囊', 'Capsule Related'),
            (r'颗粒', 'Granule Related')
        ]
        
        pattern_counts = {}
        for pattern, pattern_name in patterns:
            count = self.data[self.content_column].str.contains(pattern, na=False).sum()
            pattern_counts[pattern_name] = count
        
        # 创建图表
        plt.figure(figsize=(10, 6))
        
        pattern_names = list(pattern_counts.keys())
        counts = list(pattern_counts.values())
        
        bars = plt.bar(pattern_names, counts, color='lightblue')
        plt.xlabel('Record Patterns')
        plt.ylabel('Count')
        plt.title('Common Record Pattern Analysis')
        plt.xticks(rotation=45)
        
        # 在柱子上显示数值
        for bar, count in zip(bars, counts):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50,
                    f'{count}', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig('pattern_analysis_fixed.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 控制台输出中文信息
        print("\n备案模式统计（中文）:")
        pattern_names_cn = ['新增备案', '变更备案', '供应商备案', '注射液相关', '胶囊相关', '颗粒相关']
        for i, (pattern_en, count) in enumerate(pattern_counts.items()):
            print(f"{pattern_names_cn[i]}: {count} 次")
        
        print("✅ 模式分析图表已保存")
        return pattern_counts
    
    def create_comprehensive_analysis(self):
        """创建综合分析"""
        print("🚀 开始生成修复版图表...")
        
        if not self.load_data():
            return
        
        # 生成所有图表
        results = {}
        
        results['supplier_distribution'] = self.create_supplier_distribution_chart()
        results['change_type'] = self.create_change_type_chart()
        results['drug_category'] = self.create_drug_category_chart()
        results['text_length'] = self.create_text_length_chart()
        results['pattern_analysis'] = self.create_pattern_analysis_chart()
        
        # 生成汇总报告
        self.generate_summary_report(results)
        
        print("\n" + "="*60)
        print("✅ 所有修复版图表生成完成！")
        print("📁 生成的图表文件 (修复版):")
        print("   - supplier_distribution_fixed.png")
        print("   - change_type_distribution_fixed.png") 
        print("   - drug_category_distribution_fixed.png")
        print("   - text_length_distribution_fixed.png")
        print("   - pattern_analysis_fixed.png")
        print("   - analysis_summary_fixed.md")
        print("="*60)
    
    def extract_suppliers(self, text):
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
    
    def generate_summary_report(self, results):
        """生成汇总报告"""
        report = f"""
# 原料药备案数据图表分析报告 (修复版)

## 数据概览
- 分析时间: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}
- 总记录数: {len(self.data):,} 条
- 向量维度: {self.embeddings.shape[1]} 维

## 主要发现摘要

图表使用英文标签避免字体问题，详细中文信息见控制台输出。

### 1. 供应商分布
主要供应商出现次数排名...

### 2. 变更类型分析  
备案变更类型分布情况...

### 3. 药品类别分布
热门药品出现频率...

### 4. 文本特征分析
备案文本长度分布...

### 5. 模式分析
常见备案模式统计...

## 详细分析结果

请查看控制台输出的中文详细信息。
        """
        
        with open('analysis_summary_fixed.md', 'w', encoding='utf-8') as f:
            f.write(report)

def main():
    """主函数"""
    
    generator = FixedChartsGenerator()
    generator.create_comprehensive_analysis()

if __name__ == "__main__":
    main()