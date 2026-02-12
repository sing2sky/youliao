import pandas as pd
import re
from typing import Dict, List, Tuple, Optional

# 读取分析后的数据
try:
    df = pd.read_csv('D:\\youliaotest\\原料药备案260107_analyzed.csv', encoding='GBK')
except UnicodeDecodeError:
    try:
        df = pd.read_csv('D:\\youliaotest\\原料药备案260107_analyzed.csv', encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv('D:\\youliaotest\\原料药备案260107_analyzed.csv', encoding='GB2312')

# 定义更全面的模板模式
class TemplateAnalyzer:
    def __init__(self):
        # 药品名称模式
        self.drug_patterns = [
            r'([一-龥]+(?:注射液|胶囊|片|颗粒|粉|剂|膏|液|油|水|丸|散|丹|酒|茶|露|糖浆|合剂|口服液|喷雾剂|气雾剂|栓剂|软膏|乳膏|凝胶|贴剂|膜剂|滴耳液|滴鼻液|滴眼剂|眼膏|眼用凝胶|眼用软膏|眼用膜剂|眼用贴剂|眼用滴剂|眼用喷雾剂|眼用气雾剂|眼用栓剂))',
            r'([一-龥]+(?:原料药|原料|药品|药))',
            r'([一-龥]+(?:氯化钠|葡萄糖|甘露醇|右旋糖酐|氟康唑|氟罗沙星|替硝唑|氧氟沙星|头孢噻肟|甘草酸|阿魏酸|果糖|二磷酸|萘普生|二乙酰氨乙酸|乙二胺))',
        ]
        
        # 厂家名称模式
        self.factory_patterns = [
            r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))',
            r'([一-龥]+(?:省|市|区|县)[一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))',
        ]
        
        # 变更类型关键词
        self.change_keywords = {
            '增加': ['新增', '增加', '添加', '扩充', '拓展', '同意增加', '增加为'],
            '替换': ['替换', '更换', '变更', '改为', '变更为', '由.*变更为', '由.*改为'],
            '减少': ['减少', '缩减', '降低', '取消', '终止', '删除', '撤销'],
        }
        
        # 模板模式
        self.templates = {
            # 替换类模板
            'source_change': r'原料药来源(?:由|从)([^变]+)(?:变更为|改为)([^。，]+)',
            'supplier_change': r'原料药供应商(?:厂家)?(?:由|从)([^变]+)(?:变更为|改为)([^。，]+)',
            'agent_change': r'注册代理机构(?:由|从)([^变]+)(?:变更为|改为)([^。，]+)',
            'production_change': r'原料药产地(?:由|从)([^变]+)(?:变更为|改为)([^。，]+)',
            
            # 增加类模板
            'add_supplier': r'(?:新增|增加|同意增加)([^为]+)(?:为|作为)([^的]+)(?:的)?原料药(?:供应商|生产厂家)',
            'add_agent': r'(?:新增|增加|同意增加)([^为]+)(?:为|作为)([^的]+)(?:的)?注册代理机构',
            
            # 通用模板
            'general_change': r'(?:同意|批准|通过)([^变]+)(?:变更为|改为)([^。，]+)',
            'simple_add': r'(?:新增|增加)([^。，]+)',
        }
    
    def extract_drug_name(self, text: str) -> Optional[str]:
        """提取药品名称"""
        for pattern in self.drug_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None
    
    def extract_factory_name(self, text: str) -> Optional[str]:
        """提取厂家名称"""
        for pattern in self.factory_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None
    
    def classify_change_type(self, text: str) -> str:
        """分类变更类型"""
        text = str(text)
        for change_type, keywords in self.change_keywords.items():
            for keyword in keywords:
                if re.search(keyword, text):
                    return change_type
        return '其他'
    
    def match_template(self, text: str) -> Dict:
        """匹配模板并提取信息"""
        text = str(text)
        result = {
            'matched_template': None,
            'drug_name': None,
            'old_factory': None,
            'new_factory': None,
            'change_type': self.classify_change_type(text),
            'confidence': 0
        }
        
        # 尝试匹配模板
        for template_name, pattern in self.templates.items():
            match = re.search(pattern, text)
            if match:
                result['matched_template'] = template_name
                groups = match.groups()
                
                if template_name in ['source_change', 'supplier_change', 'agent_change', 'production_change']:
                    # 替换类模板：groups[0] = 原厂家, groups[1] = 新厂家
                    result['old_factory'] = groups[0].strip() if len(groups) > 0 else None
                    result['new_factory'] = groups[1].strip() if len(groups) > 1 else None
                    result['confidence'] = 0.8
                    
                elif template_name in ['add_supplier', 'add_agent']:
                    # 增加类模板：groups[0] = 厂家, groups[1] = 药品
                    result['new_factory'] = groups[0].strip() if len(groups) > 0 else None
                    result['drug_name'] = groups[1].strip() if len(groups) > 1 else None
                    result['confidence'] = 0.7
                    
                elif template_name == 'general_change':
                    # 通用变更模板
                    result['old_factory'] = groups[0].strip() if len(groups) > 0 else None
                    result['new_factory'] = groups[1].strip() if len(groups) > 1 else None
                    result['confidence'] = 0.6
                    
                elif template_name == 'simple_add':
                    # 简单增加模板
                    result['new_factory'] = groups[0].strip() if len(groups) > 0 else None
                    result['confidence'] = 0.5
                
                break
        
        # 如果没有匹配到模板，尝试基于关键词提取
        if not result['matched_template']:
            # 提取药品名称
            result['drug_name'] = self.extract_drug_name(text)
            
            # 提取厂家名称
            factories = []
            for pattern in self.factory_patterns:
                matches = re.findall(pattern, text)
                factories.extend(matches)
            
            if len(factories) >= 2:
                result['old_factory'] = factories[0]
                result['new_factory'] = factories[1]
                result['confidence'] = 0.4
            elif len(factories) == 1:
                result['new_factory'] = factories[0]
                result['confidence'] = 0.3
            
            if result['drug_name'] or result['new_factory'] or result['old_factory']:
                result['confidence'] = max(result['confidence'], 0.2)
        
        return result
    
    def analyze_all(self, df: pd.DataFrame) -> pd.DataFrame:
        """分析所有记录"""
        results = []
        
        for idx, row in df.iterrows():
            content = str(row['变更内容'])
            analysis = self.match_template(content)
            
            results.append({
                'index': idx,
                'original_content': content,
                'matched_template': analysis['matched_template'],
                'extracted_drug_name': analysis['drug_name'],
                'extracted_old_factory': analysis['old_factory'],
                'extracted_new_factory': analysis['new_factory'],
                'extracted_change_type': analysis['change_type'],
                'confidence': analysis['confidence'],
                'original_drug_name': row['药品名称'] if '药品名称' in df.columns else None,
                'original_factory': row['原料'] if '原料' in df.columns else None,
                'original_change_type': row['变更类型'] if '变更类型' in df.columns else None,
            })
        
        return pd.DataFrame(results)

# 执行分析
analyzer = TemplateAnalyzer()
analysis_df = analyzer.analyze_all(df)

# 输出统计结果
print("=== 高级模板分析结果 ===")
print(f"总记录数: {len(df)}")
print(f"分析记录数: {len(analysis_df)}")

# 模板匹配统计
matched_count = analysis_df['matched_template'].notna().sum()
print(f"匹配到模板的记录数: {matched_count} ({matched_count/len(df)*100:.1f}%)")

# 置信度分布
confidence_stats = analysis_df['confidence'].value_counts().sort_index()
print("\n=== 置信度分布 ===")
for conf, count in confidence_stats.items():
    print(f"置信度 {conf}: {count} 条 ({count/len(df)*100:.1f}%)")

# 变更类型提取统计
change_type_stats = analysis_df['extracted_change_type'].value_counts()
print("\n=== 提取的变更类型分布 ===")
for change_type, count in change_type_stats.items():
    print(f"{change_type}: {count} 条")

# 药品名称提取统计
drug_extracted = analysis_df['extracted_drug_name'].notna().sum()
print(f"\n药品名称提取成功: {drug_extracted} 条 ({drug_extracted/len(df)*100:.1f}%)")

# 厂家名称提取统计
factory_extracted = (analysis_df['extracted_old_factory'].notna() | analysis_df['extracted_new_factory'].notna()).sum()
print(f"厂家名称提取成功: {factory_extracted} 条 ({factory_extracted/len(df)*100:.1f}%)")

# 模板类型统计
template_stats = analysis_df['matched_template'].value_counts()
print("\n=== 模板类型分布 ===")
for template, count in template_stats.items():
    if pd.notna(template):
        print(f"{template}: {count} 条")

# 输出前10个高置信度示例
high_confidence = analysis_df[analysis_df['confidence'] >= 0.7].head(10)
print("\n=== 前10个高置信度示例 ===")
for idx, row in high_confidence.iterrows():
    print(f"\n索引: {row['index']}")
    print(f"内容: {row['original_content'][:100]}...")
    print(f"模板: {row['matched_template']}")
    print(f"药品: {row['extracted_drug_name']}")
    print(f"原厂家: {row['extracted_old_factory']}")
    print(f"新厂家: {row['extracted_new_factory']}")
    print(f"变更类型: {row['extracted_change_type']}")
    print(f"置信度: {row['confidence']}")

# 输出前10个低置信度示例
low_confidence = analysis_df[analysis_df['confidence'] < 0.3].head(10)
print(f"\n=== 前10个低置信度示例 (共{len(analysis_df[analysis_df['confidence'] < 0.3])}条) ===")
for idx, row in low_confidence.iterrows():
    print(f"\n索引: {row['index']}")
    print(f"内容: {row['original_content'][:100]}...")
    print(f"药品: {row['extracted_drug_name']}")
    print(f"厂家: {row['extracted_new_factory']}")
    print(f"置信度: {row['confidence']}")

# 保存分析结果
output_file = 'D:\\youliaotest\\模板分析结果.csv'
analysis_df.to_csv(output_file, index=False, encoding='GBK')
print(f"\n分析结果已保存到: {output_file}")

# 对比原始数据和提取数据的准确性
if '药品名称' in df.columns and '变更类型' in df.columns:
    print("\n=== 数据准确性对比 ===")
    
    # 药品名称匹配度
    drug_match = (analysis_df['extracted_drug_name'].notna() & 
                  analysis_df['original_drug_name'].notna() & 
                  (analysis_df['extracted_drug_name'] == analysis_df['original_drug_name'])).sum()
    print(f"药品名称匹配: {drug_match} 条")
    
    # 变更类型匹配度
    change_match = (analysis_df['extracted_change_type'].notna() & 
                    analysis_df['original_change_type'].notna() & 
                    (analysis_df['extracted_change_type'] == analysis_df['original_change_type'])).sum()
    print(f"变更类型匹配: {change_match} 条")