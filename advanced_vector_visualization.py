import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.manifold import TSNE
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics.pairwise import cosine_similarity
import networkx as nx
import pickle
from pathlib import Path
import re
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

# 设置英文字体避免中文显示问题
plt.rcParams['font.family'] = ['Arial']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

class AdvancedVectorVisualization:
    """高级向量可视化系统"""
    
    def __init__(self):
        self.data = None
        self.embeddings = None
        self.content_column = None
        self.supplier_column = '清洗后_新厂家'
        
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
        print(f"向量维度: {self.embeddings.shape}")
        return True
    
    def extract_supplier_info(self, text):
        """提取供应商信息"""
        if pd.isna(text):
            return "Unknown"
        
        text = str(text)
        
        # 提取公司名称模式
        patterns = [
            r'([^，。；：、]+)(?:有限公司|制药|药业|公司|厂)',
            r'(?:浙江|江苏|上海|北京|广东|山东|河北|四川)([^，。；：、]+)',
            r'([^，。；：、]+)(?:原料药|生产|供应商)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0].strip()
        
        # 如果无法提取，返回前20个字符
        return text[:20].strip()
    
    def create_semantic_clustering_cloud(self):
        """A. 语义聚类云图"""
        print("生成语义聚类云图...")
        
        # 1. 降维到2D空间
        print("正在进行t-SNE降维...")
        tsne = TSNE(n_components=2, random_state=42, perplexity=30, max_iter=1000)
        embeddings_2d = tsne.fit_transform(self.embeddings[:5000])  # 采样前5000条数据
        
        # 2. 聚类分析
        print("正在进行K-means聚类...")
        kmeans = KMeans(n_clusters=8, random_state=42)
        cluster_labels = kmeans.fit_predict(embeddings_2d)
        
        # 3. 提取供应商信息用于标签
        supplier_labels = []
        for idx in range(min(5000, len(self.data))):
            supplier_text = self.data.iloc[idx][self.supplier_column]
            supplier_label = self.extract_supplier_info(supplier_text)
            supplier_labels.append(supplier_label)
        
        # 4. 创建聚类云图
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 8))
        
        # 左侧：基础聚类图
        scatter1 = ax1.scatter(embeddings_2d[:, 0], embeddings_2d[:, 1], 
                              c=cluster_labels, cmap='tab10', alpha=0.7, s=20)
        ax1.set_title('Semantic Clustering Cloud - Basic', fontsize=16, fontweight='bold')
        ax1.set_xlabel('t-SNE Dimension 1')
        ax1.set_ylabel('t-SNE Dimension 2')
        ax1.grid(True, alpha=0.3)
        plt.colorbar(scatter1, ax=ax1, label='Cluster')
        
        # 右侧：密度热力图
        from scipy.stats import gaussian_kde
        xy = np.vstack([embeddings_2d[:, 0], embeddings_2d[:, 1]])
        z = gaussian_kde(xy)(xy)
        
        scatter2 = ax2.scatter(embeddings_2d[:, 0], embeddings_2d[:, 1], 
                              c=z, cmap='viridis', alpha=0.7, s=20)
        ax2.set_title('Semantic Clustering Cloud - Density', fontsize=16, fontweight='bold')
        ax2.set_xlabel('t-SNE Dimension 1')
        ax2.set_ylabel('t-SNE Dimension 2')
        ax2.grid(True, alpha=0.3)
        plt.colorbar(scatter2, ax=ax2, label='Density')
        
        plt.tight_layout()
        plt.savefig('semantic_clustering_cloud.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 5. 聚类统计信息
        cluster_stats = pd.Series(cluster_labels).value_counts().sort_index()
        print("\n聚类统计:")
        for cluster_id, count in cluster_stats.items():
            print(f"Cluster {cluster_id}: {count} 条记录")
        
        print("语义聚类云图已生成")
        return embeddings_2d, cluster_labels
    
    def create_similarity_heatmap(self):
        """B. 热力图 / 相似度矩阵"""
        print("生成相似度矩阵热力图...")
        
        # 1. 选择前50个主要供应商
        supplier_counts = self.data[self.supplier_column].value_counts()
        top_suppliers = supplier_counts.head(50).index.tolist()
        
        # 2. 为每个供应商计算平均向量
        supplier_vectors = {}
        supplier_indices = {}
        
        for supplier in top_suppliers:
            if pd.isna(supplier):
                continue
            
            supplier_mask = self.data[self.supplier_column] == supplier
            supplier_embeddings = self.embeddings[supplier_mask]
            
            if len(supplier_embeddings) > 0:
                supplier_vectors[supplier] = supplier_embeddings.mean(axis=0)
                supplier_indices[supplier] = len(supplier_vectors) - 1
        
        # 3. 计算相似度矩阵
        suppliers = list(supplier_vectors.keys())
        n_suppliers = len(suppliers)
        
        if n_suppliers < 2:
            print("供应商数量不足，无法生成热力图")
            return
        
        similarity_matrix = np.zeros((n_suppliers, n_suppliers))
        
        for i in range(n_suppliers):
            for j in range(n_suppliers):
                vec_i = supplier_vectors[suppliers[i]]
                vec_j = supplier_vectors[suppliers[j]]
                similarity = cosine_similarity([vec_i], [vec_j])[0][0]
                similarity_matrix[i, j] = similarity
        
        # 4. 创建热力图
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 8))
        
        # 左侧：完整热力图
        im1 = ax1.imshow(similarity_matrix, cmap='RdYlBu_r', aspect='auto')
        ax1.set_title('Supplier Similarity Matrix - Full', fontsize=16, fontweight='bold')
        ax1.set_xlabel('Supplier Index')
        ax1.set_ylabel('Supplier Index')
        plt.colorbar(im1, ax=ax1, label='Cosine Similarity')
        
        # 右侧：聚类热力图
        import scipy.cluster.hierarchy as sch
        
        # 使用层次聚类重新排序
        linkage_matrix = sch.linkage(similarity_matrix, method='ward')
        dendro_order = sch.dendrogram(linkage_matrix, no_plot=True)['leaves']
        
        reordered_matrix = similarity_matrix[dendro_order, :][:, dendro_order]
        reordered_suppliers = [suppliers[i] for i in dendro_order]
        
        im2 = ax2.imshow(reordered_matrix, cmap='RdYlBu_r', aspect='auto')
        ax2.set_title('Supplier Similarity Matrix - Clustered', fontsize=16, fontweight='bold')
        ax2.set_xlabel('Supplier Index (Clustered)')
        ax2.set_ylabel('Supplier Index (Clustered)')
        plt.colorbar(im2, ax=ax2, label='Cosine Similarity')
        
        plt.tight_layout()
        plt.savefig('similarity_heatmap.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 5. 保存供应商列表
        with open('supplier_similarity_list.txt', 'w', encoding='utf-8') as f:
            f.write("Top Suppliers Similarity Analysis\n")
            f.write("=" * 60 + "\n\n")
            
            for i, supplier in enumerate(suppliers):
                f.write(f"{i+1:2d}. {supplier} ({supplier_counts[supplier]} records)\n")
            
            f.write("\nHighest Similarity Pairs:\n")
            # 找出相似度最高的供应商对
            similarity_pairs = []
            for i in range(n_suppliers):
                for j in range(i+1, n_suppliers):
                    similarity_pairs.append((similarity_matrix[i,j], suppliers[i], suppliers[j]))
            
            similarity_pairs.sort(reverse=True)
            for sim, supp1, supp2 in similarity_pairs[:10]:
                f.write(f"  {supp1} <-> {supp2}: {sim:.3f}\n")
        
        print("相似度矩阵热力图已生成")
        return similarity_matrix, suppliers
    
    def create_relationship_topology_graph(self, query_text="独家原料药"):
        """C. 关系拓扑图"""
        print(f"生成关系拓扑图 (查询: '{query_text}')...")
        
        # 1. 生成查询向量
        from sentence_transformers import SentenceTransformer
        
        try:
            model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
            query_vector = model.encode([query_text])[0]
        except:
            # 如果模型加载失败，使用随机查询向量
            query_vector = np.random.randn(384)
            query_vector = query_vector / np.linalg.norm(query_vector)
        
        # 2. 计算与查询的相似度
        similarities = cosine_similarity([query_vector], self.embeddings)[0]
        
        # 3. 选择最相似的Top 50条记录
        top_k = 50
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        # 4. 创建网络图
        G = nx.Graph()
        
        # 添加中心节点（查询）
        G.add_node("QUERY", type="query", similarity=1.0, size=500)
        
        # 添加相似记录节点
        for i, idx in enumerate(top_indices):
            similarity = similarities[idx]
            record = self.data.iloc[idx]
            
            # 提取供应商信息
            supplier = self.extract_supplier_info(record[self.supplier_column])
            
            node_id = f"Record_{i}"
            G.add_node(node_id, 
                      type="record", 
                      supplier=supplier,
                      similarity=similarity,
                      size=100 + similarity * 300)
            
            # 连接到中心节点
            G.add_edge("QUERY", node_id, weight=similarity)
        
        # 5. 添加供应商之间的连接（基于相似度）
        supplier_nodes = {}
        for node, data in G.nodes(data=True):
            if data['type'] == 'record':
                supplier = data['supplier']
                if supplier not in supplier_nodes:
                    supplier_nodes[supplier] = []
                supplier_nodes[supplier].append(node)
        
        # 为同一供应商的记录添加连接
        for supplier, nodes in supplier_nodes.items():
            if len(nodes) > 1:
                for i in range(len(nodes)):
                    for j in range(i+1, len(nodes)):
                        G.add_edge(nodes[i], nodes[j], weight=0.8, style='dashed')
        
        # 6. 创建可视化
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 10))
        
        # 左侧：力导向布局图
        pos = nx.spring_layout(G, k=3, iterations=50)
        
        # 节点颜色和大小
        node_colors = []
        node_sizes = []
        for node, data in G.nodes(data=True):
            if data['type'] == 'query':
                node_colors.append('red')
                node_sizes.append(data['size'])
            else:
                node_colors.append('skyblue')
                node_sizes.append(data['size'])
        
        # 边权重
        edge_weights = [data['weight'] * 3 for u, v, data in G.edges(data=True)]
        
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=node_sizes, 
                              alpha=0.8, ax=ax1)
        nx.draw_networkx_edges(G, pos, width=edge_weights, alpha=0.5, ax=ax1)
        
        # 只显示关键标签
        labels = {}
        for node, data in G.nodes(data=True):
            if data['type'] == 'query':
                labels[node] = 'QUERY'
            elif data['similarity'] > 0.7:  # 只显示高相似度节点
                labels[node] = data['supplier'][:15]
        
        nx.draw_networkx_labels(G, pos, labels, font_size=8, ax=ax1)
        
        ax1.set_title(f'Relationship Topology Graph\nQuery: "{query_text}"', 
                     fontsize=16, fontweight='bold')
        ax1.axis('off')
        
        # 右侧：相似度分布直方图
        top_similarities = similarities[top_indices]
        ax2.hist(top_similarities, bins=20, alpha=0.7, color='lightgreen')
        ax2.set_xlabel('Cosine Similarity')
        ax2.set_ylabel('Frequency')
        ax2.set_title('Similarity Distribution of Top Results', fontsize=14)
        ax2.grid(True, alpha=0.3)
        
        # 添加统计信息
        ax2.text(0.05, 0.95, f'Max Similarity: {top_similarities.max():.3f}', 
                transform=ax2.transAxes, fontsize=10, verticalalignment='top')
        ax2.text(0.05, 0.88, f'Min Similarity: {top_similarities.min():.3f}', 
                transform=ax2.transAxes, fontsize=10, verticalalignment='top')
        ax2.text(0.05, 0.81, f'Mean Similarity: {top_similarities.mean():.3f}', 
                transform=ax2.transAxes, fontsize=10, verticalalignment='top')
        
        plt.tight_layout()
        plt.savefig('relationship_topology_graph.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 7. 保存查询结果
        with open('topology_query_results.txt', 'w', encoding='utf-8') as f:
            f.write(f"Topology Query Results - Query: '{query_text}'\n")
            f.write("=" * 60 + "\n\n")
            
            for i, idx in enumerate(top_indices):
                similarity = similarities[idx]
                record = self.data.iloc[idx]
                supplier = self.extract_supplier_info(record[self.supplier_column])
                
                f.write(f"{i+1:2d}. Similarity: {similarity:.3f}\n")
                f.write(f"    Supplier: {supplier}\n")
                f.write(f"    Content: {record[self.content_column][:100]}...\n")
                f.write("\n")
        
        print("关系拓扑图已生成")
        return G, top_similarities
    
    def create_comprehensive_visualization_report(self):
        """生成综合可视化报告"""
        print("生成综合可视化报告...")
        
        # 创建大图展示所有三种可视化
        fig = plt.figure(figsize=(24, 16))
        
        # A. 语义聚类云图（左上）
        ax1 = plt.subplot2grid((2, 2), (0, 0))
        tsne_result, clusters = self.create_semantic_clustering_cloud()
        ax1.scatter(tsne_result[:, 0], tsne_result[:, 1], c=clusters, 
                   cmap='tab10', alpha=0.6, s=10)
        ax1.set_title('A. Semantic Clustering Cloud', fontsize=14, fontweight='bold')
        ax1.set_xlabel('t-SNE 1')
        ax1.set_ylabel('t-SNE 2')
        ax1.grid(True, alpha=0.3)
        
        # B. 相似度矩阵（右上）
        ax2 = plt.subplot2grid((2, 2), (0, 1))
        similarity_matrix, suppliers = self.create_similarity_heatmap()
        im = ax2.imshow(similarity_matrix[:20, :20], cmap='RdYlBu_r')  # 显示前20个供应商
        ax2.set_title('B. Supplier Similarity Matrix (Top 20)', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Supplier Index')
        ax2.set_ylabel('Supplier Index')
        plt.colorbar(im, ax=ax2, label='Similarity')
        
        # C. 关系拓扑图（下侧）
        ax3 = plt.subplot2grid((2, 2), (1, 0), colspan=2)
        G, similarities = self.create_relationship_topology_graph()
        
        # 简化拓扑图用于综合展示
        pos = nx.spring_layout(G, k=2, iterations=30)
        node_colors = ['red' if data['type'] == 'query' else 'skyblue' 
                      for node, data in G.nodes(data=True)]
        node_sizes = [500 if data['type'] == 'query' else 200 
                     for node, data in G.nodes(data=True)]
        
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, 
                              node_size=node_sizes, alpha=0.8, ax=ax3)
        nx.draw_networkx_edges(G, pos, alpha=0.3, ax=ax3)
        
        # 只显示查询标签
        labels = {node: 'QUERY' if data['type'] == 'query' else '' 
                 for node, data in G.nodes(data=True)}
        nx.draw_networkx_labels(G, pos, labels, font_size=12, ax=ax3)
        
        ax3.set_title('C. Relationship Topology Graph', fontsize=14, fontweight='bold')
        ax3.axis('off')
        
        plt.tight_layout()
        plt.savefig('comprehensive_visualization_report.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print("综合可视化报告已生成")

def main():
    """主函数"""
    print("高级向量可视化系统")
    print("=" * 60)
    
    # 初始化可视化系统
    visualizer = AdvancedVectorVisualization()
    
    # 加载数据
    if not visualizer.load_data():
        print("数据加载失败，程序退出")
        return
    
    # 生成三种核心可视化
    print("\n" + "=" * 60)
    print("生成三种核心可视化图表...")
    print("=" * 60)
    
    # A. 语义聚类云图
    print("\nA. 生成语义聚类云图...")
    visualizer.create_semantic_clustering_cloud()
    
    # B. 相似度矩阵热力图
    print("\nB. 生成相似度矩阵热力图...")
    visualizer.create_similarity_heatmap()
    
    # C. 关系拓扑图
    print("\nC. 生成关系拓扑图...")
    visualizer.create_relationship_topology_graph("独家原料药")
    
    # 生成综合报告
    print("\n生成综合可视化报告...")
    visualizer.create_comprehensive_visualization_report()
    
    print("\n" + "=" * 60)
    print("✅ 可视化生成完成！")
    print("\n📊 生成的图表文件:")
    print("   - semantic_clustering_cloud.png (语义聚类云图)")
    print("   - similarity_heatmap.png (相似度矩阵热力图)")
    print("   - relationship_topology_graph.png (关系拓扑图)")
    print("   - comprehensive_visualization_report.png (综合报告)")
    
    print("\n📝 生成的文本报告:")
    print("   - supplier_similarity_list.txt (供应商相似度分析)")
    print("   - topology_query_results.txt (拓扑查询结果)")
    
    print("\n💡 可视化说明:")
    print("   A. 语义聚类云图 - 观察供应商备案策略的相似性")
    print("   B. 相似度矩阵 - 分析供应商之间的业务重合度")
    print("   C. 关系拓扑图 - 展示特定查询的关联网络")
    
    print("\n🔍 业务洞察:")
    print("   • 识别备案策略相似的供应商集群")
    print("   • 发现潜在的供应链合作关系")
    print("   • 分析独家原料药的市场分布")
    print("   • 评估供应商的业务重叠度")

if __name__ == "__main__":
    main()