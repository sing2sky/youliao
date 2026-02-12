import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.manifold import TSNE
from sklearn.cluster import KMeans
from collections import Counter
import pickle
from pathlib import Path
import re

# 设置英文字体
plt.rcParams['font.family'] = ['Arial']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

class ClusterDetailedAnalysis:
    """聚类详细分析系统"""
    
    def __init__(self):
        self.data = None
        self.embeddings = None
        self.content_column = None
        self.supplier_column = '清洗后_新厂家'
        self.change_type_column = '清洗后_变更类型'
        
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
        
        print(f"数据加载成功: {len(self.data):,} 条记录")
        return True
    
    def perform_clustering_analysis(self, sample_size=5000):
        """执行聚类分析并详细分析每个集群"""
        print("执行详细聚类分析...")
        
        # 1. 降维和聚类
        print("正在进行t-SNE降维和K-means聚类...")
        tsne = TSNE(n_components=2, random_state=42, perplexity=30, max_iter=1000)
        embeddings_2d = tsne.fit_transform(self.embeddings[:sample_size])
        
        kmeans = KMeans(n_clusters=8, random_state=42)
        cluster_labels = kmeans.fit_predict(embeddings_2d)
        
        # 2. 分析每个集群的特征
        cluster_analysis = {}
        
        for cluster_id in range(8):
            print(f"\n分析集群 {cluster_id}...")
            cluster_mask = cluster_labels == cluster_id
            cluster_indices = np.where(cluster_mask)[0]
            
            if len(cluster_indices) == 0:
                continue
            
            # 获取集群数据
            cluster_data = self.data.iloc[cluster_indices]
            cluster_embeddings = self.embeddings[cluster_indices]
            
            # 分析集群特征
            cluster_info = self._analyze_cluster_features(cluster_data, cluster_id)
            cluster_analysis[cluster_id] = cluster_info
        
        return cluster_analysis, embeddings_2d, cluster_labels
    
    def _analyze_cluster_features(self, cluster_data, cluster_id):
        """分析单个集群的特征"""
        cluster_info = {
            'cluster_id': cluster_id,
            'size': len(cluster_data),
            'suppliers': {},
            'change_types': {},
            'representative_records': [],
            'keywords': [],
            'business_characteristics': []
        }
        
        # 1. 供应商分析
        if self.supplier_column in cluster_data.columns:
            supplier_counts = cluster_data[self.supplier_column].value_counts()
            cluster_info['suppliers'] = supplier_counts.head(10).to_dict()
        
        # 2. 变更类型分析
        if self.change_type_column in cluster_data.columns:
            change_type_counts = cluster_data[self.change_type_column].value_counts()
            cluster_info['change_types'] = change_type_counts.to_dict()
        
        # 3. 代表性记录分析
        cluster_info['representative_records'] = self._extract_representative_records(cluster_data)
        
        # 4. 关键词分析
        cluster_info['keywords'] = self._extract_keywords(cluster_data)
        
        # 5. 业务特征分析
        cluster_info['business_characteristics'] = self._analyze_business_characteristics(cluster_data)
        
        return cluster_info
    
    def _extract_representative_records(self, cluster_data):
        """提取代表性记录"""
        records = []
        
        # 取前5条记录作为代表性样本
        for idx in range(min(5, len(cluster_data))):
            record = cluster_data.iloc[idx]
            content = str(record[self.content_column])[:100] + "..." if len(str(record[self.content_column])) > 100 else str(record[self.content_column])
            
            record_info = {
                'content': content,
                'supplier': str(record[self.supplier_column]) if self.supplier_column in record and pd.notna(record[self.supplier_column]) else "Unknown",
                'change_type': str(record[self.change_type_column]) if self.change_type_column in record and pd.notna(record[self.change_type_column]) else "Unknown"
            }
            records.append(record_info)
        
        return records
    
    def _extract_keywords(self, cluster_data):
        """提取关键词"""
        all_text = ' '.join([str(x) for x in cluster_data[self.content_column] if pd.notna(x)])
        
        # 常见业务关键词
        business_keywords = [
            '原料药', '供应商', '变更', '增加', '替换', '来源', '生产', '厂家',
            '有限公司', '制药', '药业', '检验', '复核', '样品', '备案', '申报'
        ]
        
        keyword_counts = {}
        for keyword in business_keywords:
            count = all_text.count(keyword)
            if count > 0:
                keyword_counts[keyword] = count
        
        # 按频率排序
        sorted_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)
        return sorted_keywords[:10]
    
    def _analyze_business_characteristics(self, cluster_data):
        """分析业务特征"""
        characteristics = []
        
        # 分析供应商集中度
        if self.supplier_column in cluster_data.columns:
            supplier_diversity = cluster_data[self.supplier_column].nunique()
            total_records = len(cluster_data)
            
            if supplier_diversity / total_records < 0.1:
                characteristics.append("供应商集中度高")
            else:
                characteristics.append("供应商多样性好")
        
        # 分析变更类型特征
        if self.change_type_column in cluster_data.columns:
            change_types = cluster_data[self.change_type_column].value_counts()
            dominant_change = change_types.index[0] if len(change_types) > 0 else "Unknown"
            characteristics.append(f"主要变更类型: {dominant_change}")
        
        # 分析内容特征
        content_lengths = cluster_data[self.content_column].astype(str).str.len()
        avg_length = content_lengths.mean()
        
        if avg_length < 50:
            characteristics.append("备案内容简洁")
        elif avg_length > 100:
            characteristics.append("备案内容详细")
        else:
            characteristics.append("备案内容中等长度")
        
        return characteristics
    
    def create_cluster_detailed_report(self, cluster_analysis):
        """创建详细聚类报告"""
        print("\n生成详细聚类分析报告...")
        
        report_content = []
        report_content.append("=" * 80)
        report_content.append("原料药备案数据聚类详细分析报告")
        report_content.append("=" * 80)
        report_content.append(f"分析时间: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_content.append(f"总记录数: {len(self.data):,} 条")
        report_content.append(f"分析样本: 5,000 条记录")
        report_content.append("")
        
        # 集群概览
        report_content.append("集群概览:")
        report_content.append("-" * 40)
        
        total_clustered = sum(info['size'] for info in cluster_analysis.values())
        for cluster_id, info in cluster_analysis.items():
            percentage = (info['size'] / total_clustered) * 100
            report_content.append(f"集群 {cluster_id}: {info['size']} 条记录 ({percentage:.1f}%)")
        
        report_content.append("")
        
        # 详细分析每个集群
        for cluster_id, info in cluster_analysis.items():
            report_content.append("=" * 60)
            report_content.append(f"集群 {cluster_id} 详细分析")
            report_content.append("=" * 60)
            
            report_content.append(f"集群规模: {info['size']} 条记录")
            
            # 主要供应商
            report_content.append("\n主要供应商:")
            for supplier, count in list(info['suppliers'].items())[:5]:
                percentage = (count / info['size']) * 100
                report_content.append(f"  • {supplier}: {count} 次 ({percentage:.1f}%)")
            
            # 变更类型分布
            report_content.append("\n变更类型分布:")
            for change_type, count in list(info['change_types'].items())[:3]:
                percentage = (count / info['size']) * 100
                report_content.append(f"  • {change_type}: {count} 次 ({percentage:.1f}%)")
            
            # 业务特征
            report_content.append("\n业务特征:")
            for char in info['business_characteristics']:
                report_content.append(f"  • {char}")
            
            # 关键词
            report_content.append("\n关键词频率:")
            for keyword, count in info['keywords'][:5]:
                report_content.append(f"  • {keyword}: {count} 次")
            
            # 代表性记录
            report_content.append("\n代表性记录:")
            for i, record in enumerate(info['representative_records'][:2]):
                report_content.append(f"  {i+1}. {record['content']}")
                report_content.append(f"     供应商: {record['supplier']}")
                report_content.append(f"     变更类型: {record['change_type']}")
                report_content.append("")
        
        # 集群对比分析
        report_content.append("=" * 80)
        report_content.append("集群对比分析")
        report_content.append("=" * 80)
        
        # 供应商重叠度分析
        report_content.append("\n供应商重叠度分析:")
        all_suppliers = set()
        cluster_suppliers = {}
        
        for cluster_id, info in cluster_analysis.items():
            cluster_suppliers[cluster_id] = set(info['suppliers'].keys())
            all_suppliers.update(cluster_suppliers[cluster_id])
        
        # 计算集群间相似度
        similarity_matrix = np.zeros((8, 8))
        for i in range(8):
            for j in range(8):
                if i in cluster_suppliers and j in cluster_suppliers:
                    intersection = len(cluster_suppliers[i] & cluster_suppliers[j])
                    union = len(cluster_suppliers[i] | cluster_suppliers[j])
                    if union > 0:
                        similarity_matrix[i, j] = intersection / union
        
        report_content.append("集群间供应商重叠度矩阵:")
        for i in range(8):
            row = [f"{similarity_matrix[i, j]:.2f}" for j in range(8)]
            report_content.append(f"集群 {i}: {'  '.join(row)}")
        
        # 保存报告
        with open('cluster_detailed_analysis_report.txt', 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_content))
        
        print("详细聚类分析报告已生成")
        return report_content
    
    def visualize_cluster_characteristics(self, cluster_analysis):
        """可视化集群特征"""
        print("生成集群特征可视化...")
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(20, 16))
        
        # 1. 集群规模分布
        cluster_sizes = [info['size'] for info in cluster_analysis.values()]
        cluster_ids = list(cluster_analysis.keys())
        
        bars = ax1.bar(cluster_ids, cluster_sizes, color=plt.cm.Set3(np.linspace(0, 1, 8)))
        ax1.set_xlabel('Cluster ID')
        ax1.set_ylabel('Number of Records')
        ax1.set_title('Cluster Size Distribution', fontsize=16, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        
        # 在柱子上添加数值
        for bar, size in zip(bars, cluster_sizes):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 10,
                    f'{size}', ha='center', va='bottom', fontsize=11)
        
        # 2. 供应商集中度
        supplier_diversity = []
        for cluster_id, info in cluster_analysis.items():
            if info['suppliers']:
                diversity = len(info['suppliers']) / info['size']
                supplier_diversity.append(diversity)
            else:
                supplier_diversity.append(0)
        
        ax2.bar(cluster_ids, supplier_diversity, color=plt.cm.Set3(np.linspace(0, 1, 8)))
        ax2.set_xlabel('Cluster ID')
        ax2.set_ylabel('Supplier Diversity (Suppliers/Records)')
        ax2.set_title('Supplier Diversity by Cluster', fontsize=16, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        # 3. 变更类型分布热力图
        change_types = set()
        for info in cluster_analysis.values():
            change_types.update(info['change_types'].keys())
        
        change_types = list(change_types)[:5]  # 取前5种变更类型
        change_matrix = np.zeros((8, len(change_types)))
        
        for i, cluster_id in enumerate(cluster_ids):
            info = cluster_analysis[cluster_id]
            for j, change_type in enumerate(change_types):
                if change_type in info['change_types']:
                    change_matrix[i, j] = info['change_types'][change_type] / info['size']
        
        im = ax3.imshow(change_matrix, cmap='YlOrRd', aspect='auto')
        ax3.set_xlabel('Change Type')
        ax3.set_ylabel('Cluster ID')
        ax3.set_title('Change Type Distribution Heatmap', fontsize=16, fontweight='bold')
        ax3.set_xticks(range(len(change_types)))
        ax3.set_xticklabels(change_types, rotation=45)
        ax3.set_yticks(range(8))
        ax3.set_yticklabels(range(8))
        plt.colorbar(im, ax=ax3, label='Proportion')
        
        # 4. 关键词词云（简化版）
        all_keywords = {}
        for info in cluster_analysis.values():
            for keyword, count in info['keywords']:
                if keyword in all_keywords:
                    all_keywords[keyword] += count
                else:
                    all_keywords[keyword] = count
        
        top_keywords = sorted(all_keywords.items(), key=lambda x: x[1], reverse=True)[:10]
        keywords, counts = zip(*top_keywords)
        
        ax4.barh(range(len(keywords)), counts, color=plt.cm.viridis(np.linspace(0, 1, len(keywords))))
        ax4.set_yticks(range(len(keywords)))
        ax4.set_yticklabels(keywords)
        ax4.set_xlabel('Frequency')
        ax4.set_title('Top Keywords Across All Clusters', fontsize=16, fontweight='bold')
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('cluster_characteristics_visualization.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print("集群特征可视化已生成")

def main():
    """主函数"""
    print("聚类详细分析系统")
    print("=" * 60)
    
    # 初始化分析系统
    analyzer = ClusterDetailedAnalysis()
    
    # 加载数据
    if not analyzer.load_data():
        print("数据加载失败，程序退出")
        return
    
    # 执行聚类分析
    cluster_analysis, embeddings_2d, cluster_labels = analyzer.perform_clustering_analysis()
    
    # 生成详细报告
    report_content = analyzer.create_cluster_detailed_report(cluster_analysis)
    
    # 生成可视化
    analyzer.visualize_cluster_characteristics(cluster_analysis)
    
    print("\n" + "=" * 60)
    print("✅ 聚类详细分析完成！")
    print("\n📊 生成的文件:")
    print("   - cluster_detailed_analysis_report.txt (详细分析报告)")
    print("   - cluster_characteristics_visualization.png (特征可视化)")
    
    print("\n🔍 分析内容包含:")
    print("   • 8个集群的详细特征分析")
    print("   • 主要供应商和变更类型分布")
    print("   • 业务特征和关键词分析")
    print("   • 集群间对比和重叠度分析")
    print("   • 代表性备案记录样本")

if __name__ == "__main__":
    main()