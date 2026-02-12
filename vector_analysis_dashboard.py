import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import re
from collections import Counter, defaultdict
from simple_vector_search import SimpleDrugFilingSearch
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

class VectorDataAnalyzer:
    """基于向量数据库的多角度数据分析器"""
    
    def __init__(self):
        self.search_system = SimpleDrugFilingSearch()
        self.data = None
        self.embeddings = None
        
    def load_data(self):
        """加载数据"""
        print("正在加载向量数据...")
        self.search_system.create_vector_data(force_rebuild=False)
        self.data = self.search_system.data
        self.embeddings = self.search_system.embeddings
        print(f"数据加载完成，共 {len(self.data)} 条记录")
    
    def analyze_supplier_distribution(self):
        """分析供应商分布"""
        print("\n=== 供应商分布分析 ===")
        
        # 提取供应商信息
        suppliers = []
        for idx, row in self.data.iterrows():
            content = str(row[self.search_system.content_column])
            
            # 从新厂家字段提取
            if '清洗后_新厂家' in row and not pd.isna(row['清洗后_新厂家']):
                supplier_text = str(row['清洗后_新厂家'])
                extracted = self.extract_suppliers(supplier_text)
                suppliers.extend(extracted)
            
            # 从原始内容提取
            extracted = self.extract_suppliers(content)
            suppliers.extend(extracted)
        
        # 统计供应商出现次数
        supplier_counter = Counter(suppliers)
        top_suppliers = supplier_counter.most_common(20)
        
        print("\n📊 供应商出现次数排名:")
        for supplier, count in top_suppliers:
            print(f"  {supplier}: {count} 次")
        
        # 绘制供应商分布图
        self.plot_supplier_distribution(top_suppliers)
        
        return top_suppliers
    
    def analyze_change_types(self):
        """分析变更类型分布"""
        print("\n=== 变更类型分析 ===")
        
        if '清洗后_变更类型' not in self.data.columns:
            print("未找到变更类型字段")
            return
        
        change_types = self.data['清洗后_变更类型'].dropna().tolist()
        change_counter = Counter(change_types)
        
        print("\n变更类型分布:")
        for change_type, count in change_counter.most_common():
            print(f"  {change_type}: {count} 次")
        
        # 绘制变更类型分布图
        self.plot_change_types(change_counter)
        
        return change_counter
    
    def analyze_drug_categories(self):
        """分析药品类别分布"""
        print("\n=== 药品类别分析 ===")
        
        # 提取药品名称
        drugs = []
        for idx, row in self.data.iterrows():
            content = str(row[self.search_system.content_column])
            
            # 从清洗后字段提取
            if '清洗后_原料名称' in row and not pd.isna(row['清洗后_原料名称']):
                drug_name = str(row['清洗后_原料名称'])
                if len(drug_name) > 2:  # 过滤过短的名称
                    drugs.append(drug_name)
            
            # 从原始内容提取药品名称
            drug_matches = re.findall(r'([一-龥]+(?:素|注射液|片|胶囊|颗粒|口服液))', content)
            drugs.extend(drug_matches)
        
        drug_counter = Counter(drugs)
        top_drugs = drug_counter.most_common(15)
        
        print("\n📊 药品出现次数排名:")
        for drug, count in top_drugs:
            print(f"  {drug}: {count} 次")
        
        # 绘制药品分布图
        self.plot_drug_distribution(top_drugs)
        
        return top_drugs
    
    def semantic_cluster_analysis(self):
        """语义聚类分析"""
        print("\n=== 语义聚类分析 ===")
        
        # 使用PCA降维可视化
        pca = PCA(n_components=2)
        embeddings_2d = pca.fit_transform(self.embeddings)
        
        # K-means聚类
        kmeans = KMeans(n_clusters=5, random_state=42)
        clusters = kmeans.fit_predict(self.embeddings)
        
        # 分析每个聚类的主题
        cluster_themes = self.analyze_cluster_themes(clusters)
        
        # 绘制聚类图
        self.plot_semantic_clusters(embeddings_2d, clusters, cluster_themes)
        
        return clusters, cluster_themes
    
    def analyze_cluster_themes(self, clusters):
        """分析聚类主题"""
        cluster_texts = defaultdict(list)
        
        for idx, cluster_id in enumerate(clusters):
            if idx < len(self.data):
                content = str(self.data.iloc[idx][self.search_system.content_column])
                cluster_texts[cluster_id].append(content)
        
        themes = {}
        for cluster_id, texts in cluster_texts.items():
            # 提取关键词
            all_text = ' '.join(texts)
            
            # 统计关键词
            words = re.findall(r'[一-龥]{2,6}', all_text)
            word_counter = Counter(words)
            
            # 过滤常见词
            common_words = {'备案', '申请', '变更', '增加', '替换', '原料药', '药品'}
            keywords = [(word, count) for word, count in word_counter.most_common(20) 
                       if word not in common_words and len(word) >= 2]
            
            themes[cluster_id] = keywords[:5]  # 取前5个关键词
        
        return themes
    
    def temporal_analysis(self):
        """时间趋势分析"""
        print("\n=== 时间趋势分析 ===")
        
        # 尝试提取日期信息
        dates = []
        date_patterns = [
            r'\d{4}年\d{1,2}月\d{1,2}日',
            r'\d{4}-\d{1,2}-\d{1,2}',
            r'\d{4}/\d{1,2}/\d{1,2}'
        ]
        
        for idx, row in self.data.iterrows():
            content = str(row[self.search_system.content_column])
            
            for pattern in date_patterns:
                matches = re.findall(pattern, content)
                dates.extend(matches)
        
        if dates:
            # 按年份统计
            years = [date[:4] for date in dates if len(date) >= 4]
            year_counter = Counter(years)
            
            print("\n📅 按年份统计:")
            for year, count in sorted(year_counter.items()):
                print(f"  {year}年: {count} 次")
            
            # 绘制时间趋势图
            self.plot_temporal_trends(year_counter)
            
            return year_counter
        else:
            print("未找到日期信息")
            return None
    
    def extract_suppliers(self, text):
        """从文本中提取供应商名称"""
        patterns = [
            r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业))',
            r'"([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业))"',
            r'：([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业))',
        ]
        
        suppliers = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            suppliers.extend(matches)
        
        return list(set(suppliers))
    
    # 绘图函数
    def plot_supplier_distribution(self, top_suppliers):
        """绘制供应商分布图"""
        suppliers, counts = zip(*top_suppliers)
        
        plt.figure(figsize=(12, 8))
        plt.barh(suppliers, counts)
        plt.xlabel('出现次数')
        plt.title('供应商分布排名')
        plt.tight_layout()
        plt.savefig('supplier_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 使用plotly创建交互式图表
        fig = px.bar(x=counts, y=suppliers, orientation='h', 
                     title='供应商分布排名（交互式）')
        fig.update_layout(xaxis_title='出现次数', yaxis_title='供应商')
        fig.write_html('supplier_distribution_interactive.html')
    
    def plot_change_types(self, change_counter):
        """绘制变更类型分布图"""
        change_types, counts = zip(*change_counter.most_common())
        
        plt.figure(figsize=(10, 6))
        plt.pie(counts, labels=change_types, autopct='%1.1f%%')
        plt.title('变更类型分布')
        plt.savefig('change_types_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 交互式饼图
        fig = px.pie(values=counts, names=change_types, title='变更类型分布')
        fig.write_html('change_types_interactive.html')
    
    def plot_drug_distribution(self, top_drugs):
        """绘制药品分布图"""
        drugs, counts = zip(*top_drugs)
        
        plt.figure(figsize=(12, 8))
        plt.barh(drugs, counts)
        plt.xlabel('出现次数')
        plt.title('药品分布排名')
        plt.tight_layout()
        plt.savefig('drug_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 交互式柱状图
        fig = px.bar(x=counts, y=drugs, orientation='h', title='药品分布排名')
        fig.update_layout(xaxis_title='出现次数', yaxis_title='药品名称')
        fig.write_html('drug_distribution_interactive.html')
    
    def plot_semantic_clusters(self, embeddings_2d, clusters, cluster_themes):
        """绘制语义聚类图"""
        plt.figure(figsize=(12, 8))
        scatter = plt.scatter(embeddings_2d[:, 0], embeddings_2d[:, 1], 
                             c=clusters, cmap='viridis', alpha=0.6)
        plt.colorbar(scatter)
        plt.title('语义聚类分析')
        plt.xlabel('PCA Component 1')
        plt.ylabel('PCA Component 2')
        
        # 添加聚类标签
        for cluster_id, theme in cluster_themes.items():
            cluster_points = embeddings_2d[clusters == cluster_id]
            if len(cluster_points) > 0:
                center = cluster_points.mean(axis=0)
                theme_text = ', '.join([word for word, _ in theme[:3]])
                plt.annotate(f'聚类{cluster_id}: {theme_text}', 
                           xy=center, xytext=(10, 10), 
                           textcoords='offset points', fontsize=8,
                           bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))
        
        plt.savefig('semantic_clusters.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 交互式聚类图
        fig = px.scatter(x=embeddings_2d[:, 0], y=embeddings_2d[:, 1], 
                        color=clusters.astype(str), 
                        title='语义聚类分析（交互式）')
        fig.write_html('semantic_clusters_interactive.html')
    
    def plot_temporal_trends(self, year_counter):
        """绘制时间趋势图"""
        years, counts = zip(*sorted(year_counter.items()))
        
        plt.figure(figsize=(12, 6))
        plt.plot(years, counts, marker='o', linewidth=2, markersize=8)
        plt.xlabel('年份')
        plt.ylabel('备案数量')
        plt.title('备案时间趋势分析')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('temporal_trends.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # 交互式趋势图
        fig = px.line(x=years, y=counts, title='备案时间趋势分析')
        fig.update_layout(xaxis_title='年份', yaxis_title='备案数量')
        fig.write_html('temporal_trends_interactive.html')
    
    def create_comprehensive_dashboard(self):
        """创建综合仪表板"""
        print("正在创建综合数据分析仪表板...")
        
        # 执行所有分析
        supplier_analysis = self.analyze_supplier_distribution()
        change_type_analysis = self.analyze_change_types()
        drug_analysis = self.analyze_drug_categories()
        cluster_analysis = self.semantic_cluster_analysis()
        temporal_analysis = self.temporal_analysis()
        
        # 创建综合报告
        self.generate_analysis_report({
            'supplier_analysis': supplier_analysis,
            'change_type_analysis': change_type_analysis,
            'drug_analysis': drug_analysis,
            'cluster_analysis': cluster_analysis,
            'temporal_analysis': temporal_analysis
        })
        
        print("\n✅ 分析完成！生成的图表文件：")
        print("  - supplier_distribution.png (.html)")
        print("  - change_types_distribution.png (.html)")
        print("  - drug_distribution.png (.html)")
        print("  - semantic_clusters.png (.html)")
        print("  - temporal_trends.png (.html)")
    
    def generate_analysis_report(self, analysis_results):
        """生成分析报告"""
        report = """
# 原料药备案数据综合分析报告

## 数据概览
- 总记录数: {total_records}
- 分析时间: {timestamp}

## 主要发现

### 1. 供应商分析
主要供应商分布情况...

### 2. 变更类型分析
备案变更类型分布...

### 3. 药品类别分析
热门药品分布...

### 4. 语义聚类分析
数据自然分组情况...

### 5. 时间趋势分析
备案活动时间分布...
        """.format(
            total_records=len(self.data),
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )
        
        with open('analysis_report.md', 'w', encoding='utf-8') as f:
            f.write(report)

def main():
    """主函数"""
    
    # 初始化分析器
    analyzer = VectorDataAnalyzer()
    
    # 加载数据
    analyzer.load_data()
    
    # 执行综合分析
    analyzer.create_comprehensive_dashboard()
    
    print("\n🎉 所有分析完成！")
    print("📊 查看生成的图表文件了解详细分析结果")

if __name__ == "__main__":
    main()