import pandas as pd
import re
from typing import Dict, List, Tuple, Optional

class IntelligentDataCleaner:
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
    
    def extract_using_template(self, text: str) -> Dict:
        """使用模板提取信息"""
        text = str(text)
        result = {
            'drug_name': None,
            'old_factory': None,
            'new_factory': None,
            'change_type': self.classify_change_type(text),
            'template_used': None
        }
        
        # 尝试匹配模板
        for template_name, pattern in self.templates.items():
            match = re.search(pattern, text)
            if match:
                result['template_used'] = template_name
                groups = match.groups()
                
                if template_name in ['source_change', 'supplier_change', 'agent_change', 'production_change']:
                    # 替换类模板：groups[0] = 原厂家, groups[1] = 新厂家
                    result['old_factory'] = groups[0].strip() if len(groups) > 0 else None
                    result['new_factory'] = groups[1].strip() if len(groups) > 1 else None
                    
                elif template_name in ['add_supplier', 'add_agent']:
                    # 增加类模板：groups[0] = 厂家, groups[1] = 药品
                    result['new_factory'] = groups[0].strip() if len(groups) > 0 else None
                    result['drug_name'] = groups[1].strip() if len(groups) > 1 else None
                    
                elif template_name == 'general_change':
                    # 通用变更模板
                    result['old_factory'] = groups[0].strip() if len(groups) > 0 else None
                    result['new_factory'] = groups[1].strip() if len(groups) > 1 else None
                    
                elif template_name == 'simple_add':
                    # 简单增加模板
                    result['new_factory'] = groups[0].strip() if len(groups) > 0 else None
                
                break
        
        return result
    
    def extract_using_keywords(self, text: str) -> Dict:
        """使用关键词提取信息"""
        text = str(text)
        result = {
            'drug_name': None,
            'old_factory': None,
            'new_factory': None,
            'change_type': self.classify_change_type(text),
            'template_used': 'keyword_based'
        }
        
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
        elif len(factories) == 1:
            result['new_factory'] = factories[0]
        
        return result
    
    def clean_content(self, content: str) -> Dict:
        """清洗单个内容"""
        # 首先尝试使用模板提取
        template_result = self.extract_using_template(content)
        
        # 如果模板提取到了有效信息，直接返回
        if template_result['template_used'] and (
            template_result['drug_name'] or 
            template_result['old_factory'] or 
            template_result['new_factory']
        ):
            return template_result
        
        # 否则使用关键词提取
        return self.extract_using_keywords(content)
    
    def clean_dataframe(self, df: pd.DataFrame, content_column: str = '变更内容') -> pd.DataFrame:
        """清洗整个数据框"""
        cleaned_data = []
        
        for idx, row in df.iterrows():
            content = str(row[content_column])
            cleaned_info = self.clean_content(content)
            
            # 创建清洗后的记录
            cleaned_record = {
                '原始索引': idx,
                '原始内容': content,
                '清洗后_变更类型': cleaned_info['change_type'],
                '清洗后_原料名称': cleaned_info['drug_name'],
                '清洗后_原厂家': cleaned_info['old_factory'],
                '清洗后_新厂家': cleaned_info['new_factory'],
                '使用的模板': cleaned_info['template_used'],
            }
            
            # 保留原始列
            for col in df.columns:
                if col != content_column:
                    cleaned_record[f'原始_{col}'] = row[col]
            
            cleaned_data.append(cleaned_record)
        
        return pd.DataFrame(cleaned_data)

def main():
    # 读取原始数据
    try:
        df = pd.read_csv('D:\\youliaotest\\原料药备案260107.csv', encoding='GBK')
    except UnicodeDecodeError:
        try:
            df = pd.read_csv('D:\\youliaotest\\原料药备案260107.csv', encoding='utf-8')
        except UnicodeDecodeError:
            df = pd.read_csv('D:\\youliaotest\\原料药备案260107.csv', encoding='GB2312')
    
    print(f"原始数据行数: {len(df)}")
    print(f"原始数据列数: {len(df.columns)}")
    print(f"原始列名: {df.columns.tolist()}")
    
    # 确定内容列
    content_column = None
    for col in df.columns:
        if '变更' in col or '内容' in col:
            content_column = col
            break
    
    if not content_column:
        # 尝试使用第5列（通常是变更内容）
        content_column = df.columns[4] if len(df.columns) > 4 else df.columns[-1]
    
    print(f"使用的内容列: {content_column}")
    
    # 创建清洗器
    cleaner = IntelligentDataCleaner()
    
    # 清洗数据
    print("开始清洗数据...")
    cleaned_df = cleaner.clean_dataframe(df, content_column)
    
    # 输出清洗统计
    print(f"\n=== 清洗结果统计 ===")
    print(f"清洗后记录数: {len(cleaned_df)}")
    
    # 变更类型统计
    change_type_stats = cleaned_df['清洗后_变更类型'].value_counts()
    print("\n变更类型分布:")
    for change_type, count in change_type_stats.items():
        print(f"  {change_type}: {count} 条 ({count/len(cleaned_df)*100:.1f}%)")
    
    # 模板使用统计
    template_stats = cleaned_df['使用的模板'].value_counts()
    print("\n模板使用分布:")
    for template, count in template_stats.items():
        print(f"  {template}: {count} 条 ({count/len(cleaned_df)*100:.1f}%)")
    
    # 提取成功率
    drug_extracted = cleaned_df['清洗后_原料名称'].notna().sum()
    factory_extracted = (cleaned_df['清洗后_原厂家'].notna() | cleaned_df['清洗后_新厂家'].notna()).sum()
    
    print(f"\n提取成功率:")
    print(f"  原料名称提取: {drug_extracted} 条 ({drug_extracted/len(cleaned_df)*100:.1f}%)")
    print(f"  厂家名称提取: {factory_extracted} 条 ({factory_extracted/len(cleaned_df)*100:.1f}%)")
    
    # 输出前10个清洗示例
    print(f"\n=== 前10个清洗示例 ===")
    for idx, row in cleaned_df.head(10).iterrows():
        print(f"\n示例 {idx+1}:")
        print(f"  原始内容: {row['原始内容'][:100]}...")
        print(f"  变更类型: {row['清洗后_变更类型']}")
        print(f"  原料名称: {row['清洗后_原料名称']}")
        print(f"  原厂家: {row['清洗后_原厂家']}")
        print(f"  新厂家: {row['清洗后_新厂家']}")
        print(f"  使用模板: {row['使用的模板']}")
    
    # 保存清洗结果
    output_file = 'D:\\youliaotest\\智能清洗后的原料药备案260107.csv'
    cleaned_df.to_csv(output_file, index=False, encoding='GBK')
    print(f"\n清洗结果已保存到: {output_file}")
    
    # 保存统计信息
    stats_file = 'D:\\youliaotest\\清洗统计信息.txt'
    with open(stats_file, 'w', encoding='utf-8') as f:
        f.write("=== 原料药备案数据清洗统计 ===\n")
        f.write(f"原始数据行数: {len(df)}\n")
        f.write(f"清洗后记录数: {len(cleaned_df)}\n\n")
        
        f.write("变更类型分布:\n")
        for change_type, count in change_type_stats.items():
            f.write(f"  {change_type}: {count} 条 ({count/len(cleaned_df)*100:.1f}%)\n")
        
        f.write("\n模板使用分布:\n")
        for template, count in template_stats.items():
            f.write(f"  {template}: {count} 条 ({count/len(cleaned_df)*100:.1f}%)\n")
        
        f.write(f"\n提取成功率:\n")
        f.write(f"  原料名称提取: {drug_extracted} 条 ({drug_extracted/len(cleaned_df)*100:.1f}%)\n")
        f.write(f"  厂家名称提取: {factory_extracted} 条 ({factory_extracted/len(cleaned_df)*100:.1f}%)\n")
    
    print(f"统计信息已保存到: {stats_file}")

if __name__ == '__main__':
    main()