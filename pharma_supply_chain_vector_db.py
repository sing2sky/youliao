#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
医药供应链关联索引向量数据库
基于5个核心维度构建具备商业情报能力的向量数据库
"""

import json
import re
import pandas as pd
from datetime import datetime
from typing import List, Dict, Tuple, Optional, Any
import logging
import chromadb
from chromadb.config import Settings
import numpy as np

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PharmaSupplyChainVectorDB:
    """医药供应链关联索引向量数据库"""
    
    def __init__(self, company_norm_file: str = None, db_path: str = "./chroma_db"):
        """
        初始化向量数据库
        
        Args:
            company_norm_file: 企业名称规范文件路径
            db_path: ChromaDB存储路径
        """
        self.db_path = db_path
        self.company_norm_dict = {}
        
        # 加载企业名称规范
        if company_norm_file:
            self._load_company_norm(company_norm_file)
        
        # 初始化ChromaDB客户端
        self.client = chromadb.PersistentClient(path=db_path)
        
        # 创建或获取集合
        try:
            self.collection = self.client.get_collection("pharma_supply_chain")
            logger.info("加载现有向量数据库集合")
        except:
            self.collection = self.client.create_collection(
                name="pharma_supply_chain",
                metadata={"hnsw:space": "cosine"}
            )
            logger.info("创建新的向量数据库集合")
        
        # 定义API供应商识别模式
        self.api_supplier_patterns = [
            r'新增.*原料药.*供应商[:：]([^，。；;]+)',
            r'增加.*原料药.*供应商[:：]([^，。；;]+)',
            r'变更为.*原料药.*供应商[:：]([^，。；;]+)',
            r'替换.*原料药.*供应商[:：]([^，。；;]+)',
            r'原料药.*供应商.*[:：]([^，。；;]+)',
            r'由([^，。；;]+)供应原料药',
            r'原料药.*由([^，。；;]+)生产',
            r'使用([^，。；;]+)的原料药'
        ]
        
        # 制剂生产企业识别模式
        self.drug_mfr_patterns = [
            r'([^，。；;]+)有限公司',
            r'([^，。；;]+)制药',
            r'([^，。；;]+)药业',
            r'([^，。；;]+)公司'
        ]
        
        # 药品品种识别模式
        self.drug_variety_patterns = [
            r'药品([^，。；;]+)',
            r'本品([^，。；;]+)',
            r'([^，。；;]+)原料药',
            r'([^，。；;]+)制剂'
        ]
    
    def _load_company_norm(self, file_path: str):
        """加载企业名称规范"""
        try:
            # 尝试多种编码
            encodings = ['gbk', 'gb2312', 'utf-8', 'latin1']
            df = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    logger.info(f"成功使用 {encoding} 编码加载企业名称规范")
                    break
                except:
                    continue
            
            if df is None:
                logger.warning("无法加载企业名称规范文件")
                return
            
            # 构建企业名称归一化字典
            for _, row in df.iterrows():
                if len(row) >= 2:
                    drug_name = str(row.iloc[0])
                    company_names = str(row.iloc[1]).split(';')
                    
                    for company in company_names:
                        company = company.strip()
                        if company and company != 'nan':
                            # 标准化企业名称
                            normalized = self._normalize_company_name(company)
                            if normalized:
                                self.company_norm_dict[normalized] = company
            
            logger.info(f"加载企业名称规范完成，共{len(self.company_norm_dict)}条记录")
            
        except Exception as e:
            logger.warning(f"加载企业名称规范失败: {e}")
    
    def _normalize_company_name(self, company_name: str) -> str:
        """标准化企业名称"""
        if not company_name or company_name == 'nan':
            return ""
        
        # 移除特殊字符和空格
        normalized = re.sub(r'[\s\-\(\)""'']', '', company_name)
        
        # 提取核心企业名称
        patterns = [
            r'^(.*?)(?:公司|有限公司|股份公司|有限责任公司|制药|药业|药厂)',
            r'^(.*?)(?:��˾|����˾|�ɷݹ�˾|�������ι�˾|��ҩ|ҩҵ|ҩ��)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, normalized)
            if match:
                return match.group(1)
        
        return normalized
    
    def _extract_metadata(self, record: Dict) -> Dict[str, Any]:
        """
        元数据提取 - 核心维度1
        提取四个关键字段作为检索过滤器
        """
        metadata = {
            'drug_product_mfr': '',      # 制剂生产企业
            'drug_variety': '',          # 备案品种  
            'filing_year': '',           # 年份
            'api_supplier': '',          # 关联原料企业
            'action_type': '',           # 变动类型
            'original_content': ''       # 原始内容（用于调试）
        }
        
        text_chunk = record.get('text_chunk', '')
        original_metadata = record.get('metadata', {})
        
        # 1. 提取制剂生产企业
        for pattern in self.drug_mfr_patterns:
            matches = re.findall(pattern, text_chunk)
            if matches:
                # 取最长的匹配结果（通常更完整）
                longest_match = max(matches, key=len)
                metadata['drug_product_mfr'] = longest_match.strip()
                break
        
        # 2. 提取备案品种
        for pattern in self.drug_variety_patterns:
            matches = re.findall(pattern, text_chunk)
            if matches:
                longest_match = max(matches, key=len)
                metadata['drug_variety'] = longest_match.strip()
                break
        
        # 3. 提取年份
        date_str = original_metadata.get('date', '')
        if date_str:
            year_match = re.search(r'(\d{4})', date_str)
            if year_match:
                metadata['filing_year'] = year_match.group(1)
        
        # 4. 提取关联原料企业（核心逻辑）
        api_supplier = self._extract_api_supplier(text_chunk)
        metadata['api_supplier'] = api_supplier
        
        # 5. 确定变动类型
        metadata['action_type'] = self._determine_action_type(text_chunk, original_metadata)
        
        # 6. 保存原始内容
        metadata['original_content'] = text_chunk[:200]  # 截断以避免过长的元数据
        
        return metadata
    
    def _extract_api_supplier(self, text: str) -> str:
        """提取关联原料企业"""
        if not text:
            return ""
        
        # 使用模式匹配提取API供应商
        suppliers_found = []
        
        for pattern in self.api_supplier_patterns:
            matches = re.findall(pattern, text)
            suppliers_found.extend(matches)
        
        if suppliers_found:
            # 取最长的匹配结果
            longest_supplier = max(suppliers_found, key=len)
            
            # 使用企业名称规范进行归一化
            normalized_supplier = self._normalize_company_name(longest_supplier)
            if normalized_supplier and normalized_supplier in self.company_norm_dict:
                return self.company_norm_dict[normalized_supplier]
            
            return longest_supplier.strip()
        
        return ""
    
    def _determine_action_type(self, text: str, original_metadata: Dict) -> str:
        """确定变动类型"""
        change_type = original_metadata.get('change_type', '')
        
        if '新增' in text or '增加' in text or change_type == '增加':
            return 'Add'
        elif '变更为' in text or '替换' in text or change_type == '替换':
            return 'Replace'
        elif '修改' in text or '变更' in text or change_type == '修改':
            return 'Update'
        else:
            return 'Unknown'
    
    def _build_supply_relationship_statement(self, metadata: Dict) -> str:
        """
        隐含逻辑建模 - 核心维度2
        构建供应关系申明文本
        """
        drug_mfr = metadata.get('drug_product_mfr', '')
        drug_variety = metadata.get('drug_variety', '')
        api_supplier = metadata.get('api_supplier', '')
        action_type = metadata.get('action_type', '')
        
        # 基础供应关系申明
        if drug_mfr and drug_variety and api_supplier:
            base_statement = f"逻辑映射：{drug_mfr} 生产的 {drug_variety}，已获准使用 {api_supplier} 供应的原料药。"
            
            # 根据变动类型添加说明
            if action_type == 'Add':
                base_statement += f" 本次为新增供应关系。"
            elif action_type == 'Replace':
                base_statement += f" 本次为替换原有供应商。"
            elif action_type == 'Update':
                base_statement += f" 本次为更新供应信息。"
            
            return base_statement
        
        # 如果信息不全，返回简化版本
        return f"药品备案信息：{metadata.get('original_content', '')}"
    
    def _create_vector_content(self, record: Dict, metadata: Dict) -> str:
        """
        构建向量文本内容
        将"制剂厂-品种-原料厂"三角关系放在句首并增加权重
        """
        # 1. 供应关系申明（高权重）
        relationship_statement = self._build_supply_relationship_statement(metadata)
        
        # 2. 原始文本内容（补充信息）
        original_text = record.get('text_chunk', '')
        
        # 3. 组合向量文本
        vector_content = f"{relationship_statement} {original_text}"
        
        return vector_content.strip()
    
    def process_and_index_data(self, input_file: str, sample_size: int = None):
        """
        处理数据并构建向量索引
        """
        try:
            # 加载清洗后的数据
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if sample_size:
                data = data[:sample_size]
            
            logger.info(f"开始处理 {len(data)} 条记录")
            
            documents = []
            metadatas = []
            ids = []
            
            for idx, record in enumerate(data):
                # 1. 提取元数据
                metadata = self._extract_metadata(record)
                
                # 2. 构建向量文本
                vector_content = self._create_vector_content(record, metadata)
                
                # 3. 准备索引数据
                documents.append(vector_content)
                metadatas.append(metadata)
                ids.append(f"record_{idx}")
                
                if (idx + 1) % 1000 == 0:
                    logger.info(f"已处理 {idx + 1}/{len(data)} 条记录")
            
            # 4. 批量添加到向量数据库
            if documents:
                self.collection.add(
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids
                )
                logger.info(f"成功索引 {len(documents)} 条记录到向量数据库")
            
            return len(documents)
            
        except Exception as e:
            logger.error(f"处理数据失败: {e}")
            return 0
    
    def query_api_chain(self, drug_name: str = None, mfr_name: str = None, limit: int = 10) -> Dict[str, Any]:
        """
        智能检索函数 - 核心维度5
        
        Args:
            drug_name: 药品品种名称
            mfr_name: 制剂生产企业名称
            limit: 返回结果数量限制
        
        Returns:
            供应链网络图谱数据
        """
        try:
            # 构建查询文本
            query_text = drug_name or mfr_name or "药品备案"
            
            # 执行语义查询（不添加过滤条件，让向量搜索处理语义匹配）
            results = self.collection.query(
                query_texts=[query_text],
                n_results=limit * 3,  # 获取更多结果用于后续过滤
                include=['metadatas', 'documents', 'distances']
            )
            
            # 构建返回结果
            response = {
                'query_conditions': {
                    'drug_name': drug_name,
                    'mfr_name': mfr_name
                },
                'total_results': len(results['metadatas'][0]) if results['metadatas'] else 0,
                'supply_chain_network': []
            }
            
            # 解析查询结果并进行后过滤
            if results['metadatas'] and results['metadatas'][0]:
                filtered_results = []
                
                for i, metadata in enumerate(results['metadatas'][0]):
                    # 应用过滤条件
                    match_conditions = True
                    
                    if drug_name:
                        # 检查药品名称是否包含查询关键词
                        drug_variety = metadata.get('drug_variety', '')
                        if drug_name not in drug_variety:
                            match_conditions = False
                    
                    if mfr_name and match_conditions:
                        # 检查生产企业是否包含查询关键词
                        drug_mfr = metadata.get('drug_product_mfr', '')
                        if mfr_name not in drug_mfr:
                            match_conditions = False
                    
                    if match_conditions:
                        supply_chain_record = {
                            'drug_product_mfr': metadata.get('drug_product_mfr', ''),
                            'drug_variety': metadata.get('drug_variety', ''),
                            'api_supplier': metadata.get('api_supplier', ''),
                            'filing_year': metadata.get('filing_year', ''),
                            'action_type': metadata.get('action_type', ''),
                            'similarity_score': 1 - results['distances'][0][i] if results['distances'] else 1.0,
                            'vector_content': results['documents'][0][i] if results['documents'] else ''
                        }
                        filtered_results.append(supply_chain_record)
                
                # 按相似度排序并限制结果数量
                filtered_results.sort(key=lambda x: x['similarity_score'], reverse=True)
                response['supply_chain_network'] = filtered_results[:limit]
            
            # 构建网络图谱统计
            if response['supply_chain_network']:
                unique_mfrs = set(r['drug_product_mfr'] for r in response['supply_chain_network'] if r['drug_product_mfr'])
                unique_drugs = set(r['drug_variety'] for r in response['supply_chain_network'] if r['drug_variety'])
                unique_suppliers = set(r['api_supplier'] for r in response['supply_chain_network'] if r['api_supplier'])
                
                response['network_statistics'] = {
                    'unique_manufacturers': len(unique_mfrs),
                    'unique_drugs': len(unique_drugs),
                    'unique_suppliers': len(unique_suppliers),
                    'total_relationships': len(response['supply_chain_network'])
                }
            
            return response
            
        except Exception as e:
            logger.error(f"查询失败: {e}")
            return {'error': str(e)}
    
    def get_supply_network_graph(self, drug_name: str = None, mfr_name: str = None) -> Dict[str, Any]:
        """
        获取供应链网络图谱数据
        """
        # 查询所有相关记录
        results = self.query_api_chain(drug_name, mfr_name, limit=1000)
        
        if 'error' in results:
            return results
        
        # 构建网络图谱
        network_data = {
            'nodes': [],
            'links': [],
            'statistics': results.get('network_statistics', {})
        }
        
        # 收集所有节点
        node_ids = set()
        
        for record in results['supply_chain_network']:
            # 添加制剂企业节点
            if record['drug_product_mfr']:
                mfr_id = f"mfr_{record['drug_product_mfr']}"
                if mfr_id not in node_ids:
                    network_data['nodes'].append({
                        'id': mfr_id,
                        'label': record['drug_product_mfr'],
                        'type': 'manufacturer',
                        'size': 20
                    })
                    node_ids.add(mfr_id)
            
            # 添加药品节点
            if record['drug_variety']:
                drug_id = f"drug_{record['drug_variety']}"
                if drug_id not in node_ids:
                    network_data['nodes'].append({
                        'id': drug_id,
                        'label': record['drug_variety'],
                        'type': 'drug',
                        'size': 15
                    })
                    node_ids.add(drug_id)
            
            # 添加供应商节点
            if record['api_supplier']:
                supplier_id = f"supplier_{record['api_supplier']}"
                if supplier_id not in node_ids:
                    network_data['nodes'].append({
                        'id': supplier_id,
                        'label': record['api_supplier'],
                        'type': 'supplier',
                        'size': 18
                    })
                    node_ids.add(supplier_id)
            
            # 添加关系链接
            if record['drug_product_mfr'] and record['drug_variety']:
                network_data['links'].append({
                    'source': f"mfr_{record['drug_product_mfr']}",
                    'target': f"drug_{record['drug_variety']}",
                    'type': 'produces',
                    'value': 1
                })
            
            if record['drug_variety'] and record['api_supplier']:
                network_data['links'].append({
                    'source': f"drug_{record['drug_variety']}",
                    'target': f"supplier_{record['api_supplier']}",
                    'type': 'uses_api',
                    'value': 1
                })
        
        return network_data

def main():
    """主函数 - 演示使用"""
    # 初始化向量数据库
    vector_db = PharmaSupplyChainVectorDB(
        company_norm_file='d:\\youliaotest\\原料-企业名称规范.csv',
        db_path='d:\\youliaotest\\pharma_supply_chain_db'
    )
    
    # 处理数据并构建索引（先处理1000条作为演示）
    print("=== 开始构建医药供应链向量数据库 ===")
    indexed_count = vector_db.process_and_index_data(
        input_file='d:\\youliaotest\\enhanced_cleaned_pharma_data.json',
        sample_size=1000
    )
    
    print(f"成功索引 {indexed_count} 条记录")
    
    # 演示查询功能
    print("\n=== 演示智能检索功能 ===")
    
    # 查询1: 按药品品种查询
    print("\n1. 查询药品品种 '盐酸曲马多' 的供应链:")
    result1 = vector_db.query_api_chain(drug_name='盐酸曲马多', limit=5)
    print(json.dumps(result1, ensure_ascii=False, indent=2))
    
    # 查询2: 按制剂企业查询
    print("\n2. 查询制剂企业 '浙江天新药业' 的供应网络:")
    result2 = vector_db.query_api_chain(mfr_name='浙江天新药业', limit=5)
    print(json.dumps(result2, ensure_ascii=False, indent=2))
    
    # 查询3: 获取网络图谱
    print("\n3. 获取供应链网络图谱数据:")
    network_data = vector_db.get_supply_network_graph(drug_name='盐酸曲马多')
    print(f"网络节点数: {len(network_data.get('nodes', []))}")
    print(f"网络链接数: {len(network_data.get('links', []))}")

if __name__ == "__main__":
    main()