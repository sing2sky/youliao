#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版医药数据清洗系统 - 专业医药数据架构师工具
功能：智能处理中文编码，自动识别列结构，高质量清洗备案数据
"""

import pandas as pd
import json
import re
import chardet
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EnhancedPharmaDataCleaner:
    """增强版医药数据清洗器"""
    
    def __init__(self):
        """初始化清洗器"""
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
    
    def detect_encoding(self, file_path: str) -> str:
        """检测文件编码"""
        with open(file_path, 'rb') as f:
            raw_data = f.read()
            result = chardet.detect(raw_data)
            encoding = result['encoding']
            confidence = result['confidence']
            logger.info(f"检测到编码: {encoding}, 置信度: {confidence}")
            return encoding if encoding else 'gbk'
    
    def load_data_with_encoding(self, file_path: str) -> pd.DataFrame:
        """使用正确编码加载数据"""
        encoding = self.detect_encoding(file_path)
        
        # 尝试多种编码方式
        encodings_to_try = [encoding, 'gbk', 'gb2312', 'utf-8', 'latin1']
        
        for enc in encodings_to_try:
            try:
                df = pd.read_csv(file_path, encoding=enc)
                logger.info(f"成功使用 {enc} 编码加载数据")
                
                # 显示列名信息
                logger.info(f"数据列名: {list(df.columns)}")
                logger.info(f"数据形状: {df.shape}")
                
                # 显示前几行数据
                if len(df) > 0:
                    logger.info("前3行数据示例:")
                    for i in range(min(3, len(df))):
                        logger.info(f"第{i+1}行: {dict(df.iloc[i])}")
                
                return df
                
            except Exception as e:
                logger.warning(f"使用 {enc} 编码失败: {e}")
                continue
        
        raise ValueError("无法使用任何编码加载数据文件")
    
    def auto_detect_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        """自动检测列名映射"""
        column_mapping = {}
        
        # 定义目标列名和可能的模式
        target_patterns = {
            'drug_name': [r'药品', r'名称', r'品名'],
            'company_name': [r'公司', r'厂家', r'企业', r'生产'],
            'approval_number': [r'批准', r'文号', r'注册', r'备案'],
            'date': [r'日期', r'时间', r'年', r'月'],
            'content': [r'内容', r'备案', r'说明', r'描述']
        }
        
        for col in df.columns:
            col_str = str(col).lower()
            
            for target, patterns in target_patterns.items():
                for pattern in patterns:
                    if re.search(pattern.lower(), col_str):
                        if target not in column_mapping:
                            column_mapping[target] = col
                            logger.info(f"检测到列映射: {target} -> {col}")
                        break
        
        # 如果自动检测失败，使用默认映射（假设前5列）
        if len(column_mapping) < 3 and len(df.columns) >= 5:
            column_mapping = {
                'drug_name': df.columns[0],
                'company_name': df.columns[1], 
                'approval_number': df.columns[2],
                'date': df.columns[3],
                'content': df.columns[4]
            }
            logger.info(f"使用默认列映射: {column_mapping}")
        
        return column_mapping
    
    def _remove_compliance_noise(self, text: str) -> str:
        """移除合规套话噪音"""
        if not text or pd.isna(text):
            return ""
        
        text_str = str(text)
        original_length = len(text_str)
        
        cleaned_text = text_str
        for pattern in self.compliance_patterns:
            cleaned_text = re.sub(pattern, '', cleaned_text)
        
        # 移除多余的空格和标点
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
        cleaned_text = re.sub(r'[，,；;。.]{2,}', '，', cleaned_text)
        
        cleaning_ratio = (original_length - len(cleaned_text)) / original_length * 100 if original_length > 0 else 0
        
        if cleaning_ratio > 10:  # 只有显著清理时才记录
            logger.debug(f"噪音剔除率: {cleaning_ratio:.1f}%")
        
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
        
        text_str = str(text)
        
        # 提取药品名称
        drug_patterns = [
            r'药品([^，。；;]+)',
            r'本品([^，。；;]+)', 
            r'([^，。；;]+)原料药',
            r'([^，。；;]+)变更'
        ]
        
        for pattern in drug_patterns:
            match = re.search(pattern, text_str)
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
            match = re.search(pattern, text_str)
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
                if keyword in text_str:
                    info['change_type'] = change_type
                    break
            if info['change_type']:
                break
        
        # 提取变更内容
        content_patterns = [
            r'内容涉及([^。]+)',
            r'涉及([^。]+)',
            r'变更([^。]+)',
            r'修改([^。]+)'
        ]
        
        for pattern in content_patterns:
            match = re.search(pattern, text_str)
            if match:
                info['change_content'] = match.group(1).strip()
                break
        
        return info
    
    def _classify_change_type(self, text: str) -> List[str]:
        """分类打标"""
        if not text:
            return ['Other']
        
        classifications = []
        text_str = str(text)
        
        for category, patterns in self.classification_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_str):
                    classifications.append(category)
                    break
        
        return classifications if classifications else ['Other']
    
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
    
    def clean_single_record(self, record_data: Dict, column_mapping: Dict) -> Dict:
        """清洗单条记录"""
        try:
            # 提取基本信息
            drug_name = record_data.get(column_mapping.get('drug_name', ''), '')
            company_name = record_data.get(column_mapping.get('company_name', ''), '')
            approval_number = record_data.get(column_mapping.get('approval_number', ''), '')
            date = record_data.get(column_mapping.get('date', ''), '')
            content = record_data.get(column_mapping.get('content', ''), '')
            
            # 1. 噪音剔除
            cleaned_content = self._remove_compliance_noise(content)
            
            # 2. 提取关键信息
            key_info = self._extract_key_information(cleaned_content)
            
            # 3. 分类打标
            classifications = self._classify_change_type(cleaned_content)
            
            # 4. 语义增强
            synthesis_data = {
                'drug_name': drug_name or key_info['drug_name'],
                'company_name': company_name or key_info['company_name'],
                'date': date,
                'change_content': key_info['change_content'] or cleaned_content
            }
            
            semantic_text = self._semantic_synthesis(synthesis_data)
            
            # 构建输出
            result = {
                'text_chunk': semantic_text,
                'metadata': {
                    'drug_name': drug_name or key_info['drug_name'],
                    'company_name': company_name or key_info['company_name'],
                    'approval_number': approval_number,
                    'date': date,
                    'change_type': key_info['change_type'],
                    'classifications': classifications,
                    'original_content_length': len(str(content)),
                    'cleaned_content_length': len(cleaned_content),
                    'cleaning_ratio': round((len(str(content)) - len(cleaned_content)) / len(str(content)) * 100, 2) if content else 0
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
            # 1. 加载数据
            df = self.load_data_with_encoding(input_file)
            
            # 2. 自动检测列映射
            column_mapping = self.auto_detect_columns(df)
            
            # 3. 处理每条记录
            results = []
            total_records = len(df)
            
            for idx, row in df.iterrows():
                record_data = dict(row)
                cleaned_record = self.clean_single_record(record_data, column_mapping)
                results.append(cleaned_record)
                
                if (idx + 1) % 1000 == 0:
                    logger.info(f"已处理 {idx + 1}/{total_records} 条记录")
            
            # 4. 保存结果
            if output_file:
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(results, f, ensure_ascii=False, indent=2)
                logger.info(f"结果已保存至: {output_file}")
            
            # 5. 统计信息
            valid_results = [r for r in results if r['text_chunk'] != '数据清洗失败']
            total_cleaning_ratio = sum(r['metadata'].get('cleaning_ratio', 0) for r in valid_results) / len(valid_results) if valid_results else 0
            
            logger.info(f"批量处理完成:")
            logger.info(f"- 总记录数: {total_records}")
            logger.info(f"- 成功处理: {len(valid_results)}")
            logger.info(f"- 平均噪音剔除率: {total_cleaning_ratio:.2f}%")
            
            return results
            
        except Exception as e:
            logger.error(f"批量处理失败: {e}")
            return []

def main():
    """主函数 - 演示使用"""
    # 初始化清洗器
    cleaner = EnhancedPharmaDataCleaner()
    
    # 处理数据
    results = cleaner.process_batch_data(
        input_file='d:\\youliaotest\\原料药备案260205.csv',
        output_file='d:\\youliaotest\\enhanced_cleaned_pharma_data.json'
    )
    
    # 显示前几条结果
    print("\n=== 清洗结果示例 ===")
    for i, result in enumerate(results[:5]):
        print(f"\n记录 {i+1}:")
        print(f"文本块: {result['text_chunk']}")
        print(f"元数据: {json.dumps(result['metadata'], ensure_ascii=False, indent=2)}")

if __name__ == "__main__":
    main()