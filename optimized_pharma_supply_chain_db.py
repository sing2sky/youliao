#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
优化版医药供应链关联索引向量数据库
实现HNSW索引 + 数据分片 + 成分穿透深度增强
"""

import json
import re
import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict, Tuple, Optional, Any
import logging
import chromadb
from chromadb.config import Settings
import time
import os

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class OptimizedPharmaSupplyChainDB:
    """优化版医药供应链关联索引向量数据库"""
    
    def __init__(self, company_norm_file: str = None, drug_component_file: str = None, db_path: str = "./optimized_chroma_db"):
        """
        初始化优化版向量数据库
        
        Args:
            company_norm_file: 企业名称规范文件路径
            drug_component_file: 药品成分表文件路径
            db_path: ChromaDB存储路径
        """
        self.db_path = db_path
        self.company_norm_dict = {}
        self.drug_component_dict = {}
        
        # 加载企业名称规范
        if company_norm_file:
            self._load_company_norm(company_norm_file)
        
        # 加载药品成分表
        if drug_component_file:
            self._load_drug_components(drug_component_file)
        
        # 初始化ChromaDB客户端（启用HNSW索引）
        self.client = chromadb.PersistentClient(path=db_path)
        
        # 创建分片集合
        self.collections = {}
        self._initialize_sharded_collections()
        
        # 定义API供应商和成分识别模式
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
        
        # 成分识别模式
        self.component_patterns = [
            r'([^，。；;]+酸)',
            r'([^，。；;]+胺)',
            r'([^，。；;]+钠)',
            r'([^，。；;]+钾)',
            r'([^，。；;]+钙)',
            r'([^，。；;]+镁)',
            r'([^，。；;]+酶)',
            r'([^，。；;]+肽)'
        ]
    
    def _initialize_sharded_collections(self):
        """初始化分片集合"""
        # 按药品品种首字母分片（26个字母+其他）
        shard_names = [chr(i) for i in range(ord('A'), ord('Z')+1)] + ['other']
        
        for shard in shard_names:
            collection_name = f"pharma_supply_chain_{shard}"
            try:
                self.collections[shard] = self.client.get_collection(collection_name)
                logger.info(f"加载现有分片集合: {collection_name}")
            except:
                # 启用HNSW索引优化
                self.collections[shard] = self.client.create_collection(
                    name=collection_name,
                    metadata={
                        "hnsw:space": "cosine",
                        "hnsw:construction_ef": 200,  # 构建时的EF参数
                        "hnsw:search_ef": 100,        # 搜索时的EF参数
                        "hnsw:M": 16                  # 每个节点的连接数
                    }
                )
                logger.info(f"创建新的分片集合: {collection_name}")
    
    def _get_shard_name(self, drug_name: str) -> str:
        """根据药品名称获取分片名称"""
        if not drug_name:
            return 'other'
        
        # 提取第一个字符
        first_char = drug_name[0].upper()
        
        if first_char.isalpha() and 'A' <= first_char <= 'Z':
            return first_char
        else:
            return 'other'
    
    def _load_company_norm(self, file_path: str):
        """加载企业名称规范"""
        try:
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
            
            for _, row in df.iterrows():
                if len(row) >= 2:
                    drug_name = str(row.iloc[0])
                    company_names = str(row.iloc[1]).split(';')
                    
                    for company in company_names:
                        company = company.strip()
                        if company and company != 'nan':
                            normalized = self._normalize_company_name(company)
                            if normalized:
                                self.company_norm_dict[normalized] = company
            
            logger.info(f"加载企业名称规范完成，共{len(self.company_norm_dict)}条记录")
            
        except Exception as e:
            logger.warning(f"加载企业名称规范失败: {e}")
    
    def _load_drug_components(self, file_path: str):
        """加载药品成分表"""
        try:
            encodings = ['gbk', 'gb2312', 'utf-8', 'latin1']
            df = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    logger.info(f"成功使用 {encoding} 编码加载药品成分表")
                    break
                except:
                    continue
            
            if df is None:
                logger.warning("无法加载药品成分表文件")
                return
            
            # 假设第一列是药品名称，第二列是成分
            for _, row in df.iterrows():
                if len(row) >= 2:
                    drug_name = str(row.iloc[0]).strip()
                    components = str(row.iloc[1]).strip()
                    
                    if drug_name and drug_name != 'nan' and components and components != 'nan':
                        # 标准化药品名称
                        normalized_drug = self._normalize_drug_name(drug_name)
                        if normalized_drug:
                            self.drug_component_dict[normalized_drug] = components
            
            logger.info(f"加载药品成分表完成，共{len(self.drug_component_dict)}条记录")
            
        except Exception as e:
            logger.warning(f"加载药品成分表失败: {e}")
    
    def _normalize_company_name(self, company_name: str) -> str:
        """标准化企业名称"""
        if not company_name or company_name == 'nan':
            return ""
        
        normalized = re.sub(r'[\s\-\(\)""'']', '', company_name)
        
        patterns = [
            r'^(.*?)(?:公司|有限公司|股份公司|有限责任公司|制药|药业|药厂)',
            r'^(.*?)(?:��˾|����˾|�ɷݹ�˾|�������ι�˾|��ҩ|ҩҵ|ҩ��)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, normalized)
            if match:
                return match.group(1)
        
        return normalized
    
    def _normalize_drug_name(self, drug_name: str) -> str:
        """标准化药品名称"""
        if not drug_name or drug_name == 'nan':
            return ""
        
        # 移除剂型、规格等后缀信息
        normalized = re.sub(r'[\s\-\(\)""'']', '', drug_name)
        
        # 移除常见剂型后缀
        patterns = [
            r'^(.*?)(?:片|胶囊|注射液|颗粒|口服液|膏|散|丸|酊|栓)',
            r'^(.*?)(?:Ƭ|��װ|ע��Һ|����|�ڷ�Һ|��|ɢ|��|Ͱ|˨)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, normalized)
            if match:
                return match.group(1)
        
        return normalized
    
    def _extract_api_supplier_enhanced(self, text: str, drug_variety: str) -> str:
        """
        增强版API供应商提取
        包含成分自动映射功能
        """
        if not text:
            return ""
        
        # 1. 传统供应商提取
        suppliers_found = []
        
        for pattern in self.api_supplier_patterns:
            matches = re.findall(pattern, text)
            suppliers_found.extend(matches)
        
        if suppliers_found:
            longest_supplier = max(suppliers_found, key=len)
            normalized_supplier = self._normalize_company_name(longest_supplier)
            if normalized_supplier and normalized_supplier in self.company_norm_dict:
                return self.company_norm_dict[normalized_supplier]
            return longest_supplier.strip()
        
        # 2. 成分自动映射（核心增强功能）
        if drug_variety:
            normalized_drug = self._normalize_drug_name(drug_variety)
            
            if normalized_drug and normalized_drug in self.drug_component_dict:
                components = self.drug_component_dict[normalized_drug]
                
                # 检查文本中是否提到成分
                for component in components.split(','):
                    component = component.strip()
                    if component and component in text:
                        # 找到成分对应的供应商（从成分表中提取）
                        supplier_from_component = self._map_component_to_supplier(component, text)
                        if supplier_from_component:
                            return supplier_from_component
        
        # 3. 成分模式识别（备用方案）
        for pattern in self.component_patterns:
            matches = re.findall(pattern, text)
            if matches:
                # 找到成分，尝试映射到供应商
                for component in matches:
                    supplier_from_component = self._map_component_to_supplier(component, text)
                    if supplier_from_component:
                        return supplier_from_component
        
        return ""
    
    def _map_component_to_supplier(self, component: str, context_text: str) -> str:
        """将成分映射到供应商"""
        if not component:
            return ""
        
        # 在上下文中寻找供应商信息
        supplier_patterns = [
            r'([^，。；;]+)有限公司',
            r'([^，。；;]+)制药',
            r'([^，。；;]+)药业',
            r'([^，。；;]+)公司'
        ]
        
        # 查找成分附近的供应商信息
        component_pos = context_text.find(component)
        if component_pos != -1:
            # 在成分前后100个字符内查找供应商
            search_start = max(0, component_pos - 100)
            search_end = min(len(context_text), component_pos + len(component) + 100)
            search_area = context_text[search_start:search_end]
            
            for pattern in supplier_patterns:
                matches = re.findall(pattern, search_area)
                if matches:
                    longest_match = max(matches, key=len)
                    normalized_supplier = self._normalize_company_name(longest_match)
                    if normalized_supplier and normalized_supplier in self.company_norm_dict:
                        return self.company_norm_dict[normalized_supplier]
                    return longest_match.strip()
        
        return ""
    
    def process_and_index_data_optimized(self, input_file: str, batch_size: int = 1000):
        """
        优化版数据处理和索引构建
        支持批量处理和分片存储
        """
        try:
            # 加载清洗后的数据
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            logger.info(f"开始处理 {len(data)} 条记录")
            
            total_indexed = 0
            
            # 按批次处理
            for batch_start in range(0, len(data), batch_size):
                batch_end = min(batch_start + batch_size, len(data))
                batch_data = data[batch_start:batch_end]
                
                logger.info(f"处理批次 {batch_start//batch_size + 1}: {batch_start}-{batch_end}")
                
                # 按分片组织数据
                sharded_data = {}
                
                for idx, record in enumerate(batch_data):
                    # 提取元数据
                    metadata = self._extract_metadata_enhanced(record)
                    
                    # 构建向量文本
                    vector_content = self._create_vector_content_enhanced(record, metadata)
                    
                    # 确定分片
                    drug_variety = metadata.get('drug_variety', '')
                    shard_name = self._get_shard_name(drug_variety)
                    
                    if shard_name not in sharded_data:
                        sharded_data[shard_name] = {
                            'documents': [],
                            'metadatas': [],
                            'ids': []
                        }
                    
                    sharded_data[shard_name]['documents'].append(vector_content)
                    sharded_data[shard_name]['metadatas'].append(metadata)
                    sharded_data[shard_name]['ids'].append(f"record_{batch_start + idx}")
                
                # 批量添加到各分片集合
                for shard_name, shard_data in sharded_data.items():
                    if shard_data['documents']:
                        self.collections[shard_name].add(
                            documents=shard_data['documents'],
                            metadatas=shard_data['metadatas'],
                            ids=shard_data['ids']
                        )
                        total_indexed += len(shard_data['documents'])
                        logger.info(f"分片 {shard_name} 添加 {len(shard_data['documents'])} 条记录")
                
                # 批次间延迟，避免内存压力
                if batch_end < len(data):
                    time.sleep(1)
            
            logger.info(f"优化版索引构建完成，共索引 {total_indexed} 条记录")
            return total_indexed
            
        except Exception as e:
            logger.error(f"优化版数据处理失败: {e}")
            return 0
    
    def _extract_metadata_enhanced(self, record: Dict) -> Dict[str, Any]:
        """增强版元数据提取"""
        metadata = {
            'drug_product_mfr': '',
            'drug_variety': '',
            'filing_year': '',
            'api_supplier': '',
            'action_type': '',
            'component_mapped': False,  # 是否通过成分映射
            'original_content': ''
        }
        
        text_chunk = record.get('text_chunk', '')
        original_metadata = record.get('metadata', {})
        
        # 提取基本信息
        drug_mfr_patterns = [r'([^，。；;]+)有限公司', r'([^，。；;]+)制药', r'([^，。；;]+)药业']
        drug_variety_patterns = [r'药品([^，。；;]+)', r'本品([^，。；;]+)', r'([^，。；;]+)原料药']
        
        for pattern in drug_mfr_patterns:
            matches = re.findall(pattern, text_chunk)
            if matches:
                metadata['drug_product_mfr'] = max(matches, key=len).strip()
                break
        
        for pattern in drug_variety_patterns:
            matches = re.findall(pattern, text_chunk)
            if matches:
                metadata['drug_variety'] = max(matches, key=len).strip()
                break
        
        # 提取年份
        date_str = original_metadata.get('date', '')
        if date_str:
            year_match = re.search(r'(\d{4})', date_str)
            if year_match:
                metadata['filing_year'] = year_match.group(1)
        
        # 增强版API供应商提取
        metadata['api_supplier'] = self._extract_api_supplier_enhanced(text_chunk, metadata['drug_variety'])
        
        # 标记是否通过成分映射
        if metadata['api_supplier'] and 'component' in text_chunk.lower():
            metadata['component_mapped'] = True
        
        # 确定变动类型
        change_type = original_metadata.get('change_type', '')
        if '新增' in text_chunk or '增加' in text_chunk or change_type == '增加':
            metadata['action_type'] = 'Add'
        elif '变更为' in text_chunk or '替换' in text_chunk or change_type == '替换':
            metadata['action_type'] = 'Replace'
        elif '修改' in text_chunk or '变更' in text_chunk or change_type == '修改':
            metadata['action_type'] = 'Update'
        else:
            metadata['action_type'] = 'Unknown'
        
        metadata['original_content'] = text_chunk[:200]
        
        return metadata
    
    def _create_vector_content_enhanced(self, record: Dict, metadata: Dict) -> str:
        """增强版向量文本构建"""
        drug_mfr = metadata.get('drug_product_mfr', '')
        drug_variety = metadata.get('drug_variety', '')
        api_supplier = metadata.get('api_supplier', '')
        action_type = metadata.get('action_type', '')
        component_mapped = metadata.get('component_mapped', False)
        
        # 基础供应关系申明
        if drug_mfr and drug_variety and api_supplier:
            base_statement = f"逻辑映射：{drug_mfr} 生产的 {drug_variety}，已获准使用 {api_supplier} 供应的原料药。"
            
            # 添加成分映射标记
            if component_mapped:
                base_statement += " 通过成分分析自动识别供应商关系。"
            
            # 添加变动类型说明
            if action_type == 'Add':
                base_statement += " 本次为新增供应关系。"
            elif action_type == 'Replace':
                base_statement += " 本次为替换原有供应商。"
            elif action_type == 'Update':
                base_statement += " 本次为更新供应信息。"
            
            return base_statement
        
        return f"药品备案信息：{metadata.get('original_content', '')}"
    
    def query_api_chain_optimized(self, drug_name: str = None, mfr_name: str = None, limit: int = 10) -> Dict[str, Any]:
        """优化版智能检索函数"""
        try:
            # 确定查询分片
            if drug_name:
                target_shard = self._get_shard_name(drug_name)
                shards_to_query = [target_shard]
            else:
                # 如果没有指定药品名称，查询所有分片
                shards_to_query = list(self.collections.keys())
            
            all_results = []
            
            for shard in shards_to_query:
                query_text = drug_name or mfr_name or "药品备案"
                
                try:
                    results = self.collections[shard].query(
                        query_texts=[query_text],
                        n_results=limit * 2,  # 每个分片获取更多结果
                        include=['metadatas', 'documents', 'distances']
                    )
                    
                    if results['metadatas'] and results['metadatas'][0]:
                        for i, metadata in enumerate(results['metadatas'][0]):
                            # 应用过滤条件
                            match_conditions = True
                            
                            if drug_name:
                                drug_variety = metadata.get('drug_variety', '')
                                if drug_name not in drug_variety:
                                    match_conditions = False
                            
                            if mfr_name and match_conditions:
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
                                    'component_mapped': metadata.get('component_mapped', False),
                                    'similarity_score': 1 - results['distances'][0][i] if results['distances'] else 1.0,
                                    'vector_content': results['documents'][0][i] if results['documents'] else '',
                                    'shard': shard
                                }
                                all_results.append(supply_chain_record)
                
                except Exception as e:
                    logger.warning(f"查询分片 {shard} 失败: {e}")
                    continue
            
            # 按相似度排序并限制结果数量
            all_results.sort(key=lambda x: x['similarity_score'], reverse=True)
            final_results = all_results[:limit]
            
            # 构建返回结果
            response = {
                'query_conditions': {
                    'drug_name': drug_name,
                    'mfr_name': mfr_name
                },
                'total_results': len(all_results),
                'final_results': len(final_results),
                'supply_chain_network': final_results,
                'shards_queried': shards_to_query
            }
            
            # 构建网络图谱统计
            if final_results:
                unique_mfrs = set(r['drug_product_mfr'] for r in final_results if r['drug_product_mfr'])
                unique_drugs = set(r['drug_variety'] for r in final_results if r['drug_variety'])
                unique_suppliers = set(r['api_supplier'] for r in final_results if r['api_supplier'])
                component_mapped_count = sum(1 for r in final_results if r.get('component_mapped', False))
                
                response['network_statistics'] = {
                    'unique_manufacturers': len(unique_mfrs),
                    'unique_drugs': len(unique_drugs),
                    'unique_suppliers': len(unique_suppliers),
                    'component_mapped_relationships': component_mapped_count,
                    'total_relationships': len(final_results)
                }
            
            return response
            
        except Exception as e:
            logger.error(f"优化版查询失败: {e}")
            return {'error': str(e)}

def main():
    """主函数 - 演示优化版系统"""
    # 初始化优化版向量数据库
    optimized_db = OptimizedPharmaSupplyChainDB(
        company_norm_file='d:\\youliaotest\\原料-企业名称规范.csv',
        drug_component_file='d:\\youliaotest\\药品成分.csv',
        db_path='d:\\youliaotest\\optimized_pharma_supply_chain_db'
    )
    
    # 处理数据并构建优化索引
    print("=== 开始构建优化版医药供应链向量数据库 ===")
    indexed_count = optimized_db.process_and_index_data_optimized(
        input_file='d:\\youliaotest\\enhanced_cleaned_pharma_data.json',
        batch_size=500
    )
    
    print(f"成功索引 {indexed_count} 条记录")
    
    # 演示优化版查询功能
    print("\n=== 演示优化版智能检索功能 ===")
    
    # 查询1: 按药品品种查询（使用成分映射）
    print("\n1. 优化查询药品品种 '盐酸曲马多' 的供应链:")
    result1 = optimized_db.query_api_chain_optimized(drug_name='盐酸曲马多', limit=10)
    print(f"总结果数: {result1.get('total_results', 0)}")
    print(f"最终结果数: {result1.get('final_results', 0)}")
    print(f"成分映射关系数: {result1.get('network_statistics', {}).get('component_mapped_relationships', 0)}")
    
    # 查询2: 按制剂企业查询
    print("\n2. 优化查询制剂企业 '浙江天新药业' 的供应网络:")
    result2 = optimized_db.query_api_chain_optimized(mfr_name='浙江天新药业', limit=10)
    print(f"总结果数: {result2.get('total_results', 0)}")
    print(f"最终结果数: {result2.get('final_results', 0)}")
    
    # 查询3: 性能测试
    print("\n3. 性能测试 - 查询常见药品:")
    test_drugs = ['头孢', '青霉素', '维生素', '胰岛素']
    
    for drug in test_drugs:
        start_time = time.time()
        result = optimized_db.query_api_chain_optimized(drug_name=drug, limit=5)
        end_time = time.time()
        
        print(f"药品 '{drug}': {result.get('final_results', 0)} 条结果, 耗时: {end_time - start_time:.3f}秒")

if __name__ == "__main__":
    main()