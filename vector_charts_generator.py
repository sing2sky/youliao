import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import pickle
from pathlib import Path
import re

# 设置中文字体和样式
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

class VectorChartsGenerator:
    """向量数据库图表生成器"""
    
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
            # 从新厂家字段提取
            if '清洗后_新厂家' in row and not pd.isna(row['清洗后_新厂家']):
                supplier_text = str(row['清洗后_新厂家'])
                extracted = self.extract_suppliers(supplier_text)
                suppliers.extend(extracted)
            
            # 从原始内容提取
            content = str(row[self.content_column])
            extracted = self.extract_suppliers(content)
            suppliers.extend(extracted)
        
        # 统计供应商出现次数
        supplier_counter = Counter(suppliers)
        top_suppliers = supplier_counter.most_common(15)
        
        if not top_suppliers:
            print("⚠️ 未找到供应商信息")
            return
        
        # 创建图表
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
        
        # 柱状图
        suppliers, counts = zip(*top_suppliers)
        ax1.barh(suppliers, counts, color='skyblue')
        ax1.set_xlabel('出现次数')
        ax1.set_title('供应商分布排名（前15名）')
        ax1.grid(True, alpha=0.3)
        
        # 饼图（前8名）
        top8_suppliers = top_suppliers[:8]
        suppliers_8, counts_8 = zip(*top8_suppliers)
        ax2.pie(counts_8, labels=suppliers_8, autopct='%1.1f%%', startangle=90)
        ax2.set_title('主要供应商占比')
        
        plt.tight_layout()
        plt.savefig('supplier_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
        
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
        
        # 创建图表
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # 饼图
        change_names, change_counts = zip(*change_counter.most_common())
        ax1.pie(change_counts, labels=change_names, autopct='%1.1f%%', startangle=90)
        ax1.set_title('变更类型分布')
        
        # 柱状图
        ax2.bar(change_names, change_counts, color=['#ff9999', '#66b3ff', '#99ff99'])
        ax2.set_xlabel('变更类型')
        ax2.set_ylabel('出现次数')
        ax2.set_title('变更类型数量统计')
        ax2.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig('change_type_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("✅ 变更类型分布图表已保存")
        return change_counter
    
    def create_drug_category_chart(self):
        """创建药品类别分布图表"""
        print("📊 生成药品类别分布图表...")
        
        # 提取药品名称
        drugs = []
        for idx, row in self.data.iterrows():
            # 从清洗后字段提取
            if '清洗后_原料名称' in row and not pd.isna(row['清洗后_原料名称']):
                drug_name = str(row['清洗后_原料名称'])
                if len(drug_name) > 2:
                    drugs.append(drug_name)
            
            # 从原始内容提取
            content = str(row[self.content_column])
            drug_matches = re.findall(r'([一-龥]+(?:素|注射液|片|胶囊|颗粒|口服液|分散片))', content)
            drugs.extend(drug_matches)
        
        drug_counter = Counter(drugs)
        top_drugs = drug_counter.most_common(12)
        
        if not top_drugs:
            print("⚠️ 未找到药品信息")
            return
        
        # 创建图表
        plt.figure(figsize=(12, 8))
        
        drugs, counts = zip(*top_drugs)
        
        # 水平柱状图
        bars = plt.barh(drugs, counts, color='lightcoral')
        plt.xlabel('出现次数')
        plt.title('药品出现次数排名（前12名）')
        
        # 在柱子上显示数值
        for bar, count in zip(bars, counts):
            plt.text(bar.get_width() + 10, bar.get_y() + bar.get_height()/2, 
                    f'{count}', ha='left', va='center')
        
        plt.tight_layout()
        plt.savefig('drug_category_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
        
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
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # 直方图
        ax1.hist(text_lengths, bins=30, color='lightgreen', alpha=0.7, edgecolor='black')
        ax1.set_xlabel('文本长度（字符数）')
        ax1.set_ylabel('频次')
        ax1.set_title('文本长度分布直方图')
        ax1.grid(True, alpha=0.3)
        
        # 箱线图
        ax2.boxplot(text_lengths, vert=True)
        ax2.set_ylabel('文本长度（字符数）')
        ax2.set_title('文本长度箱线图')
        ax2.grid(True, alpha=0.3)
        
        # 添加统计信息
        stats_text = f'''统计信息:
平均值: {text_lengths.mean():.1f}
中位数: {text_lengths.median():.1f}
标准差: {text_lengths.std():.1f}
最小值: {text_lengths.min()}
最大值: {text_lengths.max()}'''
        
        ax2.text(0.7, 0.95, stats_text, transform=ax2.transAxes, fontsize=10,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        plt.savefig('text_length_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("✅ 文本长度分布图表已保存")
        return text_lengths.describe()
    
    def create_semantic_cluster_chart(self):
        """创建语义聚类图表"""
        print("📊 生成语义聚类图表...")
        
        try:
            from sklearn.decomposition import PCA
            from sklearn.cluster import KMeans
            
            # 使用PCA降维
            pca = PCA(n_components=2)
            embeddings_2d = pca.fit_transform(self.embeddings)
            
            # K-means聚类
            kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
            clusters = kmeans.fit_predict(self.embeddings)
            
            # 创建图表
            plt.figure(figsize=(12, 8))
            
            # 散点图
            scatter = plt.scatter(embeddings_2d[:, 0], embeddings_2d[:, 1], 
                                c=clusters, cmap='viridis', alpha=0.6, s=10)
            plt.colorbar(scatter, label='聚类编号')
            plt.xlabel('PCA Component 1')
            plt.ylabel('PCA Component 2')
            plt.title('语义聚类分析（PCA降维可视化）')
            
            # 添加聚类中心
            centers_2d = pca.transform(kmeans.cluster_centers_)
            plt.scatter(centers_2d[:, 0], centers_2d[:, 1], 
                       c='red', marker='X', s=200, label='聚类中心')
            plt.legend()
            
            plt.tight_layout()
            plt.savefig('semantic_cluster_analysis.png', dpi=300, bbox_inches='tight')
            plt.show()
            
            print("✅ 语义聚类图表已保存")
            return clusters
            
        except ImportError:
            print("⚠️ 需要安装scikit-learn: pip install scikit-learn")
            return None
    
    def create_pattern_analysis_chart(self):
        """创建模式分析图表"""
        print("📊 生成模式分析图表...")
        
        # 常见模式统计
        patterns = [
            (r'同意.*增加', '新增备案'),
            (r'同意.*变更为', '变更备案'),
            (r'原料药.*供应商', '供应商备案'),
            (r'注射液', '注射液相关'),
            (r'片$', '片剂相关'),
            (r'胶囊', '胶囊相关'),
            (r'颗粒', '颗粒相关'),
            (r'口服液', '口服液相关')
        ]
        
        pattern_counts = {}
        for pattern, pattern_name in patterns:
            count = self.data[self.content_column].str.contains(pattern, na=False).sum()
            pattern_counts[pattern_name] = count
        
        # 创建图表
        plt.figure(figsize=(12, 6))
        
        pattern_names = list(pattern_counts.keys())
        counts = list(pattern_counts.values())
        
        bars = plt.bar(pattern_names, counts, color='lightblue')
        plt.xlabel('备案模式')
        plt.ylabel('出现次数')
        plt.title('常见备案模式统计')
        plt.xticks(rotation=45)
        
        # 在柱子上显示数值
        for bar, count in zip(bars, counts):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50,
                    f'{count}', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig('pattern_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("✅ 模式分析图表已保存")
        return pattern_counts
    
    def create_comprehensive_dashboard(self):
        """创建综合仪表板"""
        print("🚀 开始生成综合图表仪表板...")
        
        if not self.load_data():
            return
        
        # 生成所有图表
        results = {}
        
        results['supplier_distribution'] = self.create_supplier_distribution_chart()
        results['change_type'] = self.create_change_type_chart()
        results['drug_category'] = self.create_drug_category_chart()
        results['text_length'] = self.create_text_length_chart()
        results['semantic_cluster'] = self.create_semantic_cluster_chart()
        results['pattern_analysis'] = self.create_pattern_analysis_chart()
        
        # 生成汇总报告
        self.generate_summary_report(results)
        
        print("\n" + "="*60)
        print("✅ 所有图表生成完成！")
        print("📁 生成的图表文件:")
        print("   - supplier_distribution.png")
        print("   - change_type_distribution.png") 
        print("   - drug_category_distribution.png")
        print("   - text_length_distribution.png")
        print("   - semantic_cluster_analysis.png")
        print("   - pattern_analysis.png")
        print("   - analysis_summary.md")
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
# 原料药备案数据图表分析报告

## 数据概览
- 分析时间: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}
- 总记录数: {len(self.data):,} 条
- 向量维度: {self.embeddings.shape[1]} 维

## 主要发现摘要

### 1. 供应商分布
主要供应商出现次数排名...

### 2. 变更类型分析
备案变更类型分布情况...

### 3. 药品类别分布
热门药品出现频率...

### 4. 文本特征分析
备案文本长度分布...

### 5. 语义聚类分析
数据自然分组情况...

### 6. 模式分析
常见备案模式统计...

## 详细分析

### 供应商分析
{self._format_supplier_results(results.get('supplier_distribution'))}

### 变更类型分析
{self._format_change_type_results(results.get('change_type'))}

### 其他分析...

## 结论与建议
基于图表分析的主要发现和业务建议...
        """
        
        with open('analysis_summary.md', 'w', encoding='utf-8') as f:
            f.write(report)
    
    def _format_supplier_results(self, suppliers):
        """格式化供应商结果"""
        if not suppliers:
            return "无供应商数据"
        
        result = "主要供应商排名:\n"
        for i, (supplier, count) in enumerate(suppliers[:10], 1):
            result += f"{i}. {supplier}: {count} 次\n"
        return result
    
    def _format_change_type_results(self, change_types):
        """格式化变更类型结果"""
        if not change_types:
            return "无变更类型数据"
        
        result = "变更类型分布:\n"
        total = sum(change_types.values())
        for change_type, count in change_types.most_common():
            pct = count / total * 100
            result += f"- {change_type}: {count} 次 ({pct:.1f}%)\n"
        return result

def main():
    """主函数"""
    
    generator = VectorChartsGenerator()
    generator.create_comprehensive_dashboard()

if __name__ == "__main__":
    main()