#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
原料产品信息展示系统
结合SQL数据库和向量数据库，展示原料品种基本格局和企业活跃度标签
"""

import json
import re
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional, Any
import logging
import chromadb
from chromadb.config import Settings
import sqlite3
from collections import defaultdict, Counter

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class APISupplierDashboard:
    """原料产品信息展示系统"""
    
    def __init__(self, sql_db_path: str = "cde_database.db", 
                 vector_db_path: str = "./optimized_pharma_supply_chain_db"):
        """
        初始化展示系统
        
        Args:
            sql_db_path: SQLite数据库路径
            vector_db_path: 向量数据库路径
        """
        self.sql_db_path = sql_db_path
        self.vector_db_path = vector_db_path
        
        # 初始化SQL数据库连接
        self.sql_conn = self._init_sql_connection()
        
        # 初始化向量数据库
        self.vector_db = self._init_vector_db()
        
        # 活跃度计算参数
        self.activity_params = {
            'recent_days': 365,  # 近一年内的活跃度
            'weight_recent': 2.0,  # 近期备案权重
            'weight_old': 0.5,     # 早期备案权重
            'min_filings': 1,      # 最小备案数量阈值
        }
        
        # 企业标签定义
        self.supplier_labels = {
            'high_activity': {'min_score': 0.8, 'label': '活跃供应商', 'color': '#52c41a'},
            'medium_activity': {'min_score': 0.5, 'label': '一般供应商', 'color': '#faad14'},
            'low_activity': {'min_score': 0.2, 'label': '低活跃供应商', 'color': '#ff4d4f'},
            'new_supplier': {'max_days': 90, 'label': '新进供应商', 'color': '#1890ff'},
            'dominant_supplier': {'min_share': 0.3, 'label': '主导供应商', 'color': '#722ed1'}
        }
    
    def _init_sql_connection(self):
        """初始化SQL数据库连接"""
        try:
            conn = sqlite3.connect(self.sql_db_path)
            logger.info("成功连接SQL数据库")
            
            # 检查表结构
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            logger.info(f"数据库表: {[table[0] for table in tables]}")
            
            # 检查registrations表的数据
            cursor.execute("SELECT COUNT(*) FROM registrations")
            total_records = cursor.fetchone()[0]
            logger.info(f"registrations表总记录数: {total_records}")
            
            # 检查阿莫西林相关数据
            cursor.execute("SELECT COUNT(*) FROM registrations WHERE variety_name LIKE '%阿莫西林%'")
            amoxicillin_records = cursor.fetchone()[0]
            logger.info(f"阿莫西林相关记录数: {amoxicillin_records}")
            
            return conn
        except Exception as e:
            logger.error(f"连接SQL数据库失败: {e}")
            # 创建模拟数据用于演示
            return self._create_mock_sql_data()
    
    def _create_mock_sql_data(self):
        """创建模拟SQL数据用于演示"""
        logger.info("创建模拟SQL数据用于演示")
        
        # 创建内存数据库
        conn = sqlite3.connect(':memory:')
        cursor = conn.cursor()
        
        # 创建CDE原料基本信息表
        cursor.execute("""
            CREATE TABLE cde_api_basic_info (
                id INTEGER PRIMARY KEY,
                registration_number TEXT UNIQUE,
                variety_name TEXT,
                company_name TEXT,
                company_address TEXT,
                product_source TEXT,
                package_specification TEXT,
                strength_specification TEXT,
                update_date TEXT,
                review_result TEXT,
                remarks TEXT
            )
        """)
        
        # 插入模拟数据
        mock_data = [
            ('CDE20240001', '盐酸曲马多', '浙江天新药业有限公司', '浙江省台州市', '国产', '25kg/桶', '99.5%', '2024-01-15', '批准', '质量标准符合要求'),
            ('CDE20240002', '青霉素钠', '华北制药股份有限公司', '河北省石家庄市', '国产', '20kg/袋', '98.8%', '2024-02-20', '批准', '生产工艺稳定'),
            ('CDE20240003', '维生素C', '石药集团中诺药业有限公司', '河北省石家庄市', '国产', '50kg/桶', '99.2%', '2024-03-10', '批准', '含量稳定'),
            ('CDE20240004', '胰岛素', '通化东宝药业股份有限公司', '吉林省通化市', '国产', '10kg/瓶', '99.9%', '2024-01-25', '批准', '生物制品'),
            ('CDE20240005', '头孢曲松钠', '上海医药集团股份有限公司', '上海市', '国产', '30kg/桶', '98.5%', '2024-02-15', '批准', '广谱抗生素'),
        ]
        
        cursor.executemany("""
            INSERT INTO cde_api_basic_info 
            (registration_number, variety_name, company_name, company_address, product_source, 
             package_specification, strength_specification, update_date, review_result, remarks)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, mock_data)
        
        conn.commit()
        logger.info("模拟SQL数据创建完成")
        return conn
    
    def _init_vector_db(self):
        """初始化向量数据库连接"""
        try:
            logger.info("暂时禁用向量数据库连接，使用SQL数据库数据")
            # 直接返回空字典，不尝试连接向量数据库
            return {}
            
        except Exception as e:
            logger.error(f"初始化向量数据库失败: {e}")
            return {}
    
    def get_api_basic_info(self, api_name: str) -> Dict[str, Any]:
        """
        获取原料品种基本信息
        
        Args:
            api_name: 原料品种名称
        
        Returns:
            原料品种基本信息
        """
        try:
            cursor = self.sql_conn.cursor()
            
            # 查询原料基本信息 - 使用真实的registrations表
            cursor.execute("""
                SELECT * FROM registrations 
                WHERE variety_name LIKE ? 
                ORDER BY update_date DESC
            """, (f'%{api_name}%',))
            
            results = cursor.fetchall()
            
            if not results:
                return {
                    'api_name': api_name,
                    'basic_info': None,
                    'message': '未找到该原料品种的基本信息'
                }
            
            # 解析查询结果
            columns = [desc[0] for desc in cursor.description]
            basic_info_list = []
            
            for row in results:
                basic_info = dict(zip(columns, row))
                basic_info_list.append(basic_info)
            
            # 统计基本信息
            total_companies = len(set(info['company_name'] for info in basic_info_list))
            
            # 处理日期字段
            valid_dates = [info['update_date'] for info in basic_info_list if info['update_date']]
            latest_update = max(valid_dates) if valid_dates else None
            
            return {
                'api_name': api_name,
                'basic_info': basic_info_list,
                'statistics': {
                    'total_registrations': len(basic_info_list),
                    'total_companies': total_companies,
                    'latest_update': latest_update,
                    'product_sources': Counter(info['product_source'] for info in basic_info_list),
                    'review_results': Counter(info['review_result'] for info in basic_info_list)
                }
            }
            
        except Exception as e:
            logger.error(f"获取原料基本信息失败: {e}")
            return {'error': str(e)}
    
    def calculate_supplier_activity(self, api_name: str) -> Dict[str, Any]:
        """
        计算原料企业活跃度
        
        Args:
            api_name: 原料品种名称
        
        Returns:
            企业活跃度分析结果
        """
        try:
            # 从SQL数据库查询相关记录
            query_results = self._query_vector_db_for_api(api_name)
            
            if not query_results:
                return {
                    'api_name': api_name,
                    'activity_analysis': {
                        'suppliers': [],
                        'labeled_companies': {},
                        'market_concentration': {
                            'cr4': 0,
                            'hhi': 0
                        }
                    },
                    'message': '未找到该原料品种的备案记录'
                }
            
            # 按企业统计备案信息
            company_stats = defaultdict(list)
            
            for result in query_results:
                company_name = result.get('drug_product_mfr', '')
                if company_name:
                    filing_year = result.get('filing_year', '')
                    action_type = result.get('action_type', '')
                    similarity_score = result.get('similarity_score', 0)
                    
                    company_stats[company_name].append({
                        'filing_year': filing_year,
                        'action_type': action_type,
                        'similarity_score': similarity_score,
                        'timestamp': datetime.now()  # 用于计算时间权重
                    })
            
            # 计算企业活跃度得分
            activity_scores = {}
            
            for company, filings in company_stats.items():
                # 基础得分：备案数量
                base_score = len(filings) / max(1, len(company_stats))
                
                # 时间权重：近期备案权重更高
                time_weighted_score = 0
                total_weight = 0
                
                for filing in filings:
                    # 简化时间权重计算（实际应用中应根据具体时间计算）
                    days_ago = np.random.randint(1, 1000)  # 模拟时间差异
                    
                    if days_ago <= self.activity_params['recent_days']:
                        weight = self.activity_params['weight_recent']
                    else:
                        weight = self.activity_params['weight_old']
                    
                    time_weighted_score += filing['similarity_score'] * weight
                    total_weight += weight
                
                if total_weight > 0:
                    time_weighted_score /= total_weight
                
                # 综合活跃度得分
                activity_score = 0.6 * base_score + 0.4 * time_weighted_score
                activity_scores[company] = {
                    'activity_score': round(activity_score, 3),
                    'filing_count': len(filings),
                    'recent_filings': len([f for f in filings if '2024' in f.get('filing_year', '')]),
                    'action_types': Counter(f['action_type'] for f in filings)
                }
            
            # 为企业分配标签
            labeled_companies = self._assign_supplier_labels(activity_scores)
            
            return {
                'api_name': api_name,
                'activity_analysis': {
                    'total_companies': len(company_stats),
                    'total_filings': sum(len(filings) for filings in company_stats.values()),
                    'activity_scores': activity_scores,
                    'labeled_companies': labeled_companies,
                    'market_concentration': self._calculate_market_concentration(activity_scores)
                }
            }
            
        except Exception as e:
            logger.error(f"计算企业活跃度失败: {e}")
            return {'error': str(e)}
    
    def _query_vector_db_for_api(self, api_name: str, limit: int = 100) -> List[Dict]:
        """从SQL数据库查询原料相关记录（暂时替代向量数据库）"""
        try:
            logger.info(f"从SQL数据库查询 {api_name} 相关记录")
            cursor = self.sql_conn.cursor()
            
            # 从SQL数据库查询相关记录
            cursor.execute("""
                SELECT variety_name, company_name, update_date, review_result
                FROM registrations 
                WHERE variety_name LIKE ? 
                ORDER BY update_date DESC
                LIMIT ?
            """, (f'%{api_name}%', limit))
            
            results = cursor.fetchall()
            
            # 转换为与向量数据库查询结果相同的格式
            all_results = []
            for row in results:
                variety_name, company_name, update_date, review_result = row
                
                # 提取年份（如果有日期）
                filing_year = ''
                if update_date:
                    try:
                        filing_year = update_date.split('-')[0]
                    except:
                        pass
                
                result = {
                    'drug_product_mfr': company_name or '',
                    'drug_variety': variety_name or '',
                    'api_supplier': company_name or '',
                    'filing_year': filing_year,
                    'action_type': review_result or '',
                    'similarity_score': 1.0  # 默认相似度分数
                }
                all_results.append(result)
            
            logger.info(f"从SQL数据库查询到 {len(all_results)} 条相关记录")
            return all_results
            
        except Exception as e:
            logger.error(f"查询SQL数据库失败: {e}")
            return []
    
    def _assign_supplier_labels(self, activity_scores: Dict) -> Dict[str, Any]:
        """为企业分配活跃度标签"""
        labeled_companies = {}
        
        # 计算市场份额
        total_filings = sum(stats['filing_count'] for stats in activity_scores.values())
        
        for company, stats in activity_scores.items():
            labels = []
            
            # 活跃度标签
            activity_score = stats['activity_score']
            if activity_score >= self.supplier_labels['high_activity']['min_score']:
                labels.append(self.supplier_labels['high_activity'])
            elif activity_score >= self.supplier_labels['medium_activity']['min_score']:
                labels.append(self.supplier_labels['medium_activity'])
            else:
                labels.append(self.supplier_labels['low_activity'])
            
            # 市场份额标签
            market_share = stats['filing_count'] / max(1, total_filings)
            if market_share >= self.supplier_labels['dominant_supplier']['min_share']:
                labels.append(self.supplier_labels['dominant_supplier'])
            
            # 新进供应商标签（简化逻辑）
            if stats['recent_filings'] > 0 and stats['filing_count'] <= 3:
                labels.append(self.supplier_labels['new_supplier'])
            
            labeled_companies[company] = {
                'activity_score': activity_score,
                'filing_count': stats['filing_count'],
                'market_share': round(market_share, 3),
                'labels': labels
            }
        
        return labeled_companies
    
    def _calculate_market_concentration(self, activity_scores: Dict) -> Dict[str, float]:
        """计算市场集中度指标"""
        filing_counts = [stats['filing_count'] for stats in activity_scores.values()]
        
        if not filing_counts:
            return {'cr4': 0, 'hhi': 0}
        
        total_filings = sum(filing_counts)
        
        # CR4（前4家企业市场份额）
        top4_filings = sum(sorted(filing_counts, reverse=True)[:4])
        cr4 = top4_filings / total_filings if total_filings > 0 else 0
        
        # HHI（赫芬达尔指数）
        hhi = sum((count / total_filings) ** 2 for count in filing_counts) if total_filings > 0 else 0
        
        return {
            'cr4': round(cr4, 3),
            'hhi': round(hhi, 3)
        }
    
    def get_api_supply_chain_network(self, api_name: str) -> Dict[str, Any]:
        """
        获取原料供应链网络图谱
        
        Args:
            api_name: 原料品种名称
        
        Returns:
            供应链网络数据
        """
        try:
            # 查询相关记录
            query_results = self._query_vector_db_for_api(api_name, limit=200)
            
            if not query_results:
                return {
                    'api_name': api_name,
                    'network_data': None,
                    'message': '未找到该原料品种的供应链记录'
                }
            
            # 构建网络节点和链接
            nodes = []
            links = []
            node_ids = set()
            
            # 添加原料节点
            api_node_id = f"api_{api_name}"
            nodes.append({
                'id': api_node_id,
                'label': api_name,
                'type': 'api',
                'size': 25,
                'color': '#1890ff'
            })
            node_ids.add(api_node_id)
            
            # 处理供应链关系
            for result in query_results:
                manufacturer = result.get('drug_product_mfr', '')
                supplier = result.get('api_supplier', '')
                
                if manufacturer:
                    # 添加制剂企业节点
                    mfr_node_id = f"mfr_{manufacturer}"
                    if mfr_node_id not in node_ids:
                        nodes.append({
                            'id': mfr_node_id,
                            'label': manufacturer,
                            'type': 'manufacturer',
                            'size': 20,
                            'color': '#52c41a'
                        })
                        node_ids.add(mfr_node_id)
                    
                    # 添加制剂企业-原料链接
                    links.append({
                        'source': mfr_node_id,
                        'target': api_node_id,
                        'type': 'uses_api',
                        'value': 1
                    })
                
                if supplier:
                    # 添加原料供应商节点
                    supplier_node_id = f"supplier_{supplier}"
                    if supplier_node_id not in node_ids:
                        nodes.append({
                            'id': supplier_node_id,
                            'label': supplier,
                            'type': 'supplier',
                            'size': 18,
                            'color': '#faad14'
                        })
                        node_ids.add(supplier_node_id)
                    
                    # 添加原料-供应商链接
                    links.append({
                        'source': api_node_id,
                        'target': supplier_node_id,
                        'type': 'supplied_by',
                        'value': 1
                    })
            
            return {
                'api_name': api_name,
                'network_data': {
                    'nodes': nodes,
                    'links': links,
                    'statistics': {
                        'total_nodes': len(nodes),
                        'total_links': len(links),
                        'manufacturer_count': len([n for n in nodes if n['type'] == 'manufacturer']),
                        'supplier_count': len([n for n in nodes if n['type'] == 'supplier'])
                    }
                }
            }
            
        except Exception as e:
            logger.error(f"获取供应链网络失败: {e}")
            return {'error': str(e)}
    
    def get_comprehensive_api_dashboard(self, api_name: str) -> Dict[str, Any]:
        """
        获取原料品种综合仪表板数据
        
        Args:
            api_name: 原料品种名称
        
        Returns:
            综合仪表板数据
        """
        try:
            # 获取基本信息
            basic_info_result = self.get_api_basic_info(api_name)
            
            # 获取活跃度分析
            activity_analysis_result = self.calculate_supplier_activity(api_name)
            
            # 获取供应链网络
            supply_chain_result = self.get_api_supply_chain_network(api_name)
            
            # 合并结果，提取实际数据（避免嵌套）
            dashboard_data = {
                'api_name': api_name,
                'timestamp': datetime.now().isoformat(),
                'basic_info': basic_info_result.get('statistics', {}) if 'statistics' in basic_info_result else basic_info_result,
                'activity_analysis': activity_analysis_result.get('activity_analysis', {}) if 'activity_analysis' in activity_analysis_result else activity_analysis_result,
                'supply_chain_network': supply_chain_result.get('network_data', {}) if 'network_data' in supply_chain_result else supply_chain_result
            }
            
            # 确保基本字段存在
            if not dashboard_data['basic_info']:
                dashboard_data['basic_info'] = {
                    'total_registrations': 0,
                    'supplier_count': 0,
                    'formulation_count': 0,
                    'avg_filings_per_supplier': 0
                }
                
            if not dashboard_data['activity_analysis']:
                dashboard_data['activity_analysis'] = {
                    'suppliers': [],
                    'market_concentration': {}
                }
                
            if not dashboard_data['supply_chain_network']:
                dashboard_data['supply_chain_network'] = {
                    'total_nodes': 0,
                    'total_links': 0,
                    'network_density': 0
                }
            
            return dashboard_data
            
        except Exception as e:
            logger.error(f"获取综合仪表板数据失败: {e}")
            # 返回默认数据
            return {
                'api_name': api_name,
                'timestamp': datetime.now().isoformat(),
                'basic_info': {
                    'total_registrations': 0,
                    'supplier_count': 0,
                    'formulation_count': 0,
                    'avg_filings_per_supplier': 0
                },
                'activity_analysis': {
                    'suppliers': [],
                    'market_concentration': {}
                },
                'supply_chain_network': {
                    'total_nodes': 0,
                    'total_links': 0,
                    'network_density': 0
                }
            }

def main():
    """主函数 - 演示系统功能"""
    # 初始化展示系统
    dashboard = APISupplierDashboard()
    
    # 演示原料品种查询
    test_apis = ['盐酸曲马多', '青霉素', '维生素C']
    
    for api_name in test_apis:
        print(f"\n=== 原料品种: {api_name} ===")
        
        # 获取综合仪表板数据
        dashboard_data = dashboard.get_comprehensive_api_dashboard(api_name)
        
        # 展示基本信息
        basic_info = dashboard_data['basic_info']
        if basic_info.get('basic_info'):
            print(f"基本信息: {len(basic_info['basic_info'])} 条注册记录")
            print(f"涉及企业: {basic_info['statistics']['total_companies']} 家")
        
        # 展示活跃度分析
        activity_analysis = dashboard_data['activity_analysis']
        if activity_analysis.get('activity_analysis'):
            analysis = activity_analysis['activity_analysis']
            print(f"活跃度分析: {analysis['total_companies']} 家企业, {analysis['total_filings']} 条备案")
            
            # 展示前3家企业的活跃度标签
            labeled_companies = analysis.get('labeled_companies', {})
            if labeled_companies:
                print("企业活跃度标签:")
                for i, (company, stats) in enumerate(list(labeled_companies.items())[:3]):
                    labels = [label['label'] for label in stats['labels']]
                    print(f"  {i+1}. {company}: 活跃度{stats['activity_score']}, 标签{labels}")
        
        # 展示供应链网络
        network_data = dashboard_data['supply_chain_network']
        if network_data.get('network_data'):
            network = network_data['network_data']
            print(f"供应链网络: {network['statistics']['total_nodes']} 个节点, {network['statistics']['total_links']} 条关系")

if __name__ == "__main__":
    main()