#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
医药数据清洗系统 - 专业医药数据架构师工具
功能：将非结构化的备案文本清洗为向量数据库可索引的高质量数据
"""

import pandas as pd
import json
import re
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PharmaDataCleaner:
    """医药数据清洗器 - 专业医药数据架构师工具"""
    
    def __init__(self, company_norm_file: str = None):
        """
        初始化清洗器
        
        Args:
            company_norm_file: 企业名称规范文件路径
        """
        self.company_norm_file = company_norm_file
        self.company_norm_dict = {}
        
        # 加载企业名称规范
        if company_norm_file:
            self._load_company_norm()
        
        # 定义合规套话模式（噪音剔除）
        self.compliance_patterns = [
            # 责任声明类
            r'我公司对真实性负责',
            r'对申报资料的真实性负责',
            r'将持续关注安全性',
            r'确保产品质量',
            r'符合相关规定',
            
            # 程序套话类
            r'经审查，同意',
            r'按照相关规定',
            r'根据国家要求',
            r'经样品送检，结果符合规定',
            r'已备案',
            
            # 格式套话类
            r'申请备案事宜',
            r'本品变更原料药产地',
            r'的备案资料已收到',
            r'经企业申报资料审查',
            r'经样品送检'
        ]
        
        # 分类关键词模式
        self.classification_patterns = {
            'SupplyChain_Change': [
                r'增加.*供应商',
                r'新增.*供应商',
                r'变更为.*供应商',
                r'增加.*产地',
                r'新增.*产地',
                r'变更为.*产地',
                r'原料药.*供应商.*变更',
                r'原料药.*产地.*变更'
            ],
            'Site_Change': [
                r'生产地址变更',
                r'场地搬迁',
                r'新增车间',
                r'新增生产线',
                r'注册地址变更',
                r'地址.*变更',
                r'场地.*变更'
            ],
            'Attribute_Update': [
                r'质量标准',
                r'分析方法',
                r'有效期延长',
                r'包材变更',
                r'标签变更',
                r'包装变更',
                r'执行标准',
                r'规格变更'
            ]
        }
    
    def _load_company_norm(self):
        """加载企业名称规范"""
        try:
            # 尝试多种编码方式
            encodings = ['gbk', 'gb2312', 'utf-8', 'latin1']
            df = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(self.company_norm_file, encoding=encoding)
                    logger.info(f"成功使用 {encoding} 编码加载企业名称规范")
                    break
                except UnicodeDecodeError:
                    continue
            
            if df is None:
                logger.warning("无法使用任何编码加载企业名称规范文件")
                return
                
            # 假设第一列是药品名称，第二列是企业名称
            for _, row in df.iterrows():
                company_names = str(row.iloc[1]).split(';')
                for company in company_names:
                    company = company.strip()
                    if company and company != 'nan':
                        # 提取标准化的企业名称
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
        
        # 提取核心企业名称（去除地址等额外信息）
        patterns = [
            r'^(.*?)(?:公司|有限公司|股份公司|有限责任公司|制药|药业|药厂)',
            r'^(.*?)(?:��˾|����˾|�ɷݹ�˾|�������ι�˾|��ҩ|ҩҵ|ҩ��)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, normalized)
            if match:
                return match.group(1)
        
        return normalized
    
    def _remove_compliance_noise(self, text: str) -> str:
        """移除合规套话噪音"""
        if not text:
            return ""
        
        cleaned_text = text
        for pattern in self.compliance_patterns:
            cleaned_text = re.sub(pattern, '', cleaned_text)
        
        # 移除多余的空格和标点
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
        cleaned_text = re.sub(r'[，,；;。.]{2,}', '，', cleaned_text)
        
        return cleaned_text
    
    def _extract_key_information(self, text: str) -> Dict[str, str]:
        """提取关键信息"""
        info = {
            'drug_name': '',
            'company_name': '',
            'change_type': '',
            'change_content': '',
            'date': '',
            'approval_number': ''
        }
        
        if not text:
            return info
        
        # 提取药品名称（从备案内容中提取）
        drug_patterns = [
            r'药品([^，。；;]+)',
            r'本品([^，。；;]+)',
            r'([^，。；;]+)原料药',
            r'([^，。；;]+)变更'
        ]
        
        for pattern in drug_patterns:
            match = re.search(pattern, text)
            if match:
                info['drug_name'] = match.group(1).strip()
                break
        
        # 提取企业名称
        company_patterns = [
            r'由([^，。；;]+)生产',
            r'([^，。；;]+)有限公司',
            r'([^，。；;]+)制药',
            r'([^，。；;]+)药业'
        ]
        
        for pattern in company_patterns:
            match = re.search(pattern, text)
            if match:
                info['company_name'] = match.group(1).strip()
                break
        
        # 提取变更类型
        change_patterns = {
            '增加': ['增加', '新增', '添加'],
            '替换': ['变更为', '更换为', '替换为'],
            '修改': ['修改', '变更', '调整']
        }
        
        for change_type, keywords in change_patterns.items():
            for keyword in keywords:
                if keyword in text:
                    info['change_type'] = change_type
                    break
            if info['change_type']:
                break
        
        # 提取变更内容（核心内容）
        content_patterns = [
            r'内容涉及([^。]+)',
            r'涉及([^。]+)',
            r'变更([^。]+)',
            r'修改([^。]+)'
        ]
        
        for pattern in content_patterns:
            match = re.search(pattern, text)
            if match:
                info['change_content'] = match.group(1).strip()
                break
        
        return info
    
    def _classify_change_type(self, text: str) -> List[str]:
        """分类打标"""
        classifications = []
        
        for category, patterns in self.classification_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    classifications.append(category)
                    break
        
        return classifications if classifications else ['Other']
    
    def _align_entities(self, company_name: str, context_text: str) -> str:
        """实体对齐"""
        if not company_name:
            return ""
        
        # 首先尝试从上下文中提取完整的企业名称
        context_companies = re.findall(r'([^，。；;]+?(?:公司|有限公司|股份公司))', context_text)
        
        for context_company in context_companies:
            if company_name in context_company:
                return context_company
        
        # 如果企业名称规范字典不为空，尝试匹配
        if self.company_norm_dict:
            normalized_input = self._normalize_company_name(company_name)
            for norm_key, full_name in self.company_norm_dict.items():
                if normalized_input and norm_key in normalized_input:
                    return full_name
        
        return company_name
    
    def _semantic_synthesis(self, row_data: Dict) -> str:
        """语义增强 - 生成语义增强的文本块"""
        drug_name = row_data.get('drug_name', '')
        company_name = row_data.get('company_name', '')
        date = row_data.get('date', '')
        change_content = row_data.get('change_content', '')
        
        # 构建语义增强的文本
        parts = []
        
        if drug_name:
            parts.append(f"药品{drug_name}")
        
        if company_name:
            parts.append(f"由{company_name}")
        
        if date:
            parts.append(f"于{date}")
        
        if change_content:
            parts.append(f"进行变更备案，内容涉及{change_content}")
        
        return " ".join(parts) if parts else "药品备案信息"
    
    def clean_single_record(self, record_data: Dict) -> Dict:
        """清洗单条记录"""
        try:
            # 提取基本信息
            drug_name = record_data.get('药品名称', '')
            company_name = record_data.get('生产厂家', '')
            approval_number = record_data.get('批准文号', '')
            date = record_data.get('日期', '')
            content = record_data.get('备案内容', '')
            
            # 1. 噪音剔除
            cleaned_content = self._remove_compliance_noise(content)
            
            # 2. 提取关键信息
            key_info = self._extract_key_information(cleaned_content)
            
            # 3. 实体对齐
            aligned_company = self._align_entities(
                key_info.get('company_name', company_name), 
                cleaned_content
            )
            
            # 4. 分类打标
            classifications = self._classify_change_type(cleaned_content)
            
            # 5. 语义增强
            synthesis_data = {
                'drug_name': drug_name or key_info['drug_name'],
                'company_name': aligned_company,
                'date': date,
                'change_content': key_info['change_content'] or cleaned_content
            }
            
            semantic_text = self._semantic_synthesis(synthesis_data)
            
            # 构建输出
            result = {
                'text_chunk': semantic_text,
                'metadata': {
                    'drug_name': drug_name or key_info['drug_name'],
                    'company_name': aligned_company,
                    'approval_number': approval_number,
                    'date': date,
                    'change_type': key_info['change_type'],
                    'classifications': classifications,
                    'original_content_length': len(content),
                    'cleaned_content_length': len(cleaned_content),
                    'cleaning_ratio': round((len(content) - len(cleaned_content)) / len(content) * 100, 2) if content else 0
                }
            }
            
            return result
            
        except Exception as e:
            logger.error(f"清洗记录失败: {e}")
            return {
                'text_chunk': '数据清洗失败',
                'metadata': {'error': str(e)}
            }
    
    def process_batch_data(self, input_file: str, output_file: str = None) -> List[Dict]:
        """批量处理数据"""
        try:
            # 读取输入数据 - 尝试多种编码
            encodings = ['gbk', 'gb2312', 'utf-8', 'latin1']
            df = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(input_file, encoding=encoding)
                    logger.info(f"成功使用 {encoding} 编码加载输入数据")
                    break
                except UnicodeDecodeError:
                    continue
            
            if df is None:
                logger.error("无法使用任何编码加载输入数据文件")
                return []
            
            # 假设列名结构（根据实际数据调整）
            column_mapping = {
                '药品名称': '药品名称',
                '生产厂家': '生产厂家', 
                '批准文号': '批准文号',
                '日期': '日期',
                '备案内容': '备案内容'
            }
            
            # 处理每条记录
            results = []
            total_records = len(df)
            
            for idx, row in df.iterrows():
                record_data = {}
                for target_col, source_col in column_mapping.items():
                    if source_col in df.columns:
                        record_data[target_col] = str(row[source_col])
                    else:
                        # 尝试自动匹配列
                        for col in df.columns:
                            if target_col in col:
                                record_data[target_col] = str(row[col])
                                break
                        else:
                            record_data[target_col] = ""
                
                cleaned_record = self.clean_single_record(record_data)
                results.append(cleaned_record)
                
                if (idx + 1) % 100 == 0:
                    logger.info(f"已处理 {idx + 1}/{total_records} 条记录")
            
            # 保存结果
            if output_file:
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(results, f, ensure_ascii=False, indent=2)
                logger.info(f"结果已保存至: {output_file}")
            
            # 统计信息
            total_cleaning_ratio = sum(r['metadata'].get('cleaning_ratio', 0) for r in results) / len(results)
            logger.info(f"批量处理完成，平均噪音剔除率: {total_cleaning_ratio:.2f}%")
            
            return results
            
        except Exception as e:
            logger.error(f"批量处理失败: {e}")
            return []

def main():
    """主函数 - 演示使用"""
    # 初始化清洗器
    cleaner = PharmaDataCleaner(company_norm_file='d:\\youliaotest\\原料-企业名称规范.csv')
    
    # 处理数据
    results = cleaner.process_batch_data(
        input_file='d:\\youliaotest\\原料药备案260205.csv',
        output_file='d:\\youliaotest\\cleaned_pharma_data.json'
    )
    
    # 显示前几条结果
    print("\n=== 清洗结果示例 ===")
    for i, result in enumerate(results[:5]):
        print(f"\n记录 {i+1}:")
        print(f"文本块: {result['text_chunk']}")
        print(f"元数据: {json.dumps(result['metadata'], ensure_ascii=False, indent=2)}")

if __name__ == "__main__":
    main()