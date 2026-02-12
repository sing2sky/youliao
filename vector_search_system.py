import pandas as pd
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import pickle
import os
from typing import List, Dict, Tuple
import re

class DrugFilingVectorSearch:
    """原料药备案向量搜索系统"""
    
    def __init__(self, model_name: str = 'paraphrase-multilingual-MiniLM-L12-v2'):
        """
        初始化向量搜索系统
        
        Args:
            model_name: 使用的预训练模型名称
        """
        self.model_name = model_name
        self.model = None
        self.index = None
        self.data = None
        self.embeddings = None
        self.index_file = 'D:\\youliaotest\\filing_vectors.index'
        self.data_file = 'D:\\youliaotest\\filing_data.pkl'
        
    def load_data(self, file_path: str = 'D:\\youliaotest\\智能清洗后的原料药备案260107.csv') -> pd.DataFrame:
        """
        加载清洗后的数据
        
        Args:
            file_path: 数据文件路径
            
        Returns:
            加载的数据框
        """
        try:
            df = pd.read_csv(file_path, encoding='GBK')
        except UnicodeDecodeError:
            try:
                df = pd.read_csv(file_path, encoding='utf-8')
            except UnicodeDecodeError:
                df = pd.read_csv(file_path, encoding='GB2312')
        
        print(f"加载数据成功，共 {len(df)} 条记录")
        print(f"列名: {df.columns.tolist()}")
        
        # 检查是否有原始内容列
        content_columns = [col for col in df.columns if '原始内容' in col or 'ԭʼ' in col]
        if content_columns:
            self.content_column = content_columns[0]
            print(f"使用内容列: {self.content_column}")
        else:
            # 尝试使用第一列作为内容
            self.content_column = df.columns[0]
            print(f"未找到原始内容列，使用第一列: {self.content_column}")
        
        # 过滤掉空内容
        df = df[df[self.content_column].notna()]
        df = df[df[self.content_column].str.strip() != '']
        
        print(f"过滤后有效记录数: {len(df)}")
        return df
    
    def initialize_model(self):
        """初始化句子嵌入模型"""
        print(f"正在加载模型: {self.model_name}")
        self.model = SentenceTransformer(self.model_name)
        print("模型加载完成")
    
    def preprocess_text(self, text: str) -> str:
        """
        预处理文本
        
        Args:
            text: 原始文本
            
        Returns:
            预处理后的文本
        """
        if pd.isna(text):
            return ""
        
        text = str(text)
        
        # 移除多余的空格和换行符
        text = re.sub(r'\s+', ' ', text).strip()
        
        # 移除特殊字符但保留中文和基本标点
        text = re.sub(r'[^\u4e00-\u9fff\w\s，。；：！？（）《》""\-]', '', text)
        
        return text
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        生成文本向量
        
        Args:
            texts: 文本列表
            
        Returns:
            向量数组
        """
        if self.model is None:
            self.initialize_model()
        
        print("正在生成文本向量...")
        
        # 分批处理以避免内存问题
        batch_size = 1000
        embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i + batch_size]
            batch_embeddings = self.model.encode(batch_texts, show_progress_bar=True)
            embeddings.append(batch_embeddings)
        
        embeddings = np.vstack(embeddings)
        print(f"向量生成完成，维度: {embeddings.shape}")
        
        return embeddings
    
    def build_index(self, embeddings: np.ndarray):
        """
        构建FAISS索引
        
        Args:
            embeddings: 向量数组
        """
        print("正在构建FAISS索引...")
        
        # 使用内积相似度（余弦相似度）
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)
        
        # 归一化向量以使用内积计算余弦相似度
        faiss.normalize_L2(embeddings)
        self.index.add(embeddings)
        
        print(f"索引构建完成，包含 {self.index.ntotal} 个向量")
    
    def create_vector_index(self, force_rebuild: bool = False):
        """
        创建向量索引
        
        Args:
            force_rebuild: 是否强制重新构建索引
        """
        # 检查是否已有索引文件
        if not force_rebuild and os.path.exists(self.index_file) and os.path.exists(self.data_file):
            print("检测到已有索引文件，正在加载...")
            try:
                self.index = faiss.read_index(self.index_file)
                with open(self.data_file, 'rb') as f:
                    saved_data = pickle.load(f)
                self.data = saved_data['data']
                self.embeddings = saved_data['embeddings']
                print("索引加载成功")
                return
            except Exception as e:
                print(f"加载索引失败: {e}，将重新构建")
        
        # 加载数据
        self.data = self.load_data()
        
        # 预处理文本
        print("正在预处理文本...")
        texts = self.data[self.content_column].apply(self.preprocess_text).tolist()
        
        # 生成向量
        self.embeddings = self.generate_embeddings(texts)
        
        # 构建索引
        self.build_index(self.embeddings)
        
        # 保存索引和数据
        self.save_index()
    
    def save_index(self):
        """保存索引和数据"""
        print("正在保存索引和数据...")
        
        # 保存FAISS索引
        faiss.write_index(self.index, self.index_file)
        
        # 保存数据
        saved_data = {
            'data': self.data,
            'embeddings': self.embeddings,
            'content_column': self.content_column
        }
        
        with open(self.data_file, 'wb') as f:
            pickle.dump(saved_data, f)
        
        print("索引和数据保存完成")
    
    def search_similar(self, query: str, top_k: int = 10) -> List[Dict]:
        """
        搜索相似记录
        
        Args:
            query: 查询文本
            top_k: 返回最相似的前k个结果
            
        Returns:
            相似记录列表，包含相似度和原始信息
        """
        if self.index is None or self.data is None:
            raise ValueError("请先调用 create_vector_index() 方法构建索引")
        
        # 预处理查询文本
        processed_query = self.preprocess_text(query)
        
        # 生成查询向量
        query_embedding = self.model.encode([processed_query])
        
        # 归一化查询向量
        faiss.normalize_L2(query_embedding)
        
        # 搜索相似向量
        similarities, indices = self.index.search(query_embedding, min(top_k, self.index.ntotal))
        
        # 构建结果
        results = []
        for i, (similarity, idx) in enumerate(zip(similarities[0], indices[0])):
            if idx < len(self.data):
                record = self.data.iloc[idx]
                
                result = {
                    'rank': i + 1,
                    'similarity': float(similarity),
                    'original_content': record[self.content_column],
                    'index': int(idx)
                }
                
                # 添加其他有用信息
                for col in record.index:
                    if col != self.content_column and not pd.isna(record[col]):
                        result[str(col)] = record[col]
                
                results.append(result)
        
        return results
    
    def search_by_supplier_change(self, supplier_keywords: str, top_k: int = 10) -> List[Dict]:
        """
        专门搜索供应商变动相关的记录
        
        Args:
            supplier_keywords: 供应商相关关键词
            top_k: 返回最相似的前k个结果
            
        Returns:
            供应商变动相关记录
        """
        # 构建更具体的查询
        query = f"供应商变更 {supplier_keywords} 原料药来源变更为"
        
        # 使用通用搜索
        results = self.search_similar(query, top_k)
        
        # 过滤出包含供应商变动关键词的结果
        supplier_keywords_list = ['供应商', '厂家', '变更为', '变更', '替换', '增加']
        filtered_results = []
        
        for result in results:
            content = result['original_content']
            if any(keyword in content for keyword in supplier_keywords_list):
                filtered_results.append(result)
        
        return filtered_results[:top_k] if filtered_results else results[:top_k]
    
    def print_results(self, results: List[Dict]):
        """
        格式化打印搜索结果
        
        Args:
            results: 搜索结果列表
        """
        if not results:
            print("未找到相似记录")
            return
        
        for i, result in enumerate(results):
            print(f"\n=== 第 {result['rank']} 个相似结果 ===")
            print(f"相似度: {result['similarity']:.4f}")
            print(f"索引: {result['index']}")
            print(f"原始内容: {result['original_content'][:200]}...")
            
            # 打印其他有用信息
            useful_columns = ['清洗后_变更类型', '清洗后_原料名称', '清洗后_原厂家', '清洗后_新厂家']
            for col in useful_columns:
                if col in result and not pd.isna(result[col]):
                    print(f"{col}: {result[col]}")

def main():
    """主函数 - 演示向量搜索系统的使用"""
    
    # 初始化搜索系统
    search_system = DrugFilingVectorSearch()
    
    # 创建向量索引（如果已有索引文件会直接加载）
    print("正在创建向量索引...")
    search_system.create_vector_index(force_rebuild=False)
    
    # 测试查询示例
    test_queries = [
        "原料药供应商变更",
        "氟康唑氯化钠注射液原料药来源",
        "增加新的原料药生产厂家",
        "重庆药品检验所复核检验",
        "原料药来源变更为浙江天新药业"
    ]
    
    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"查询: {query}")
        print('='*60)
        
        # 执行搜索
        results = search_system.search_similar(query, top_k=5)
        
        # 打印结果
        search_system.print_results(results)
    
    # 专门搜索供应商变动
    print(f"\n{'='*60}")
    print("专门搜索供应商变动相关记录:")
    print('='*60)
    
    supplier_results = search_system.search_by_supplier_change("浙江", top_k=5)
    search_system.print_results(supplier_results)

if __name__ == "__main__":
    main()