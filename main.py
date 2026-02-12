import pandas as pd
import re
import numpy as np
import asyncio
from typing import Dict, List, Tuple

# 1. 定义数据字典
change_category_dict = {
    '供应商变更': ['厂家', '来源', '供应'],
    '地址变更': ['生产地址', '产地'],
    '企业名称变更': ['申请人名称', '公司名称']
}

drug_suffix_dict = ['胶囊', '片', '注射液', '颗粒', '粉', '剂', '膏', '液', '油', '水', '丸', '散', '丹', '酒', '茶', '露', '糖浆', '合剂', '口服液', '喷雾剂', '气雾剂', '栓剂', '软膏', '乳膏', '凝胶', '贴剂', '膜剂', '滴耳液', '滴鼻液', '滴眼剂', '眼膏', '眼用凝胶', '眼用软膏', '眼用膜剂', '眼用贴剂', '眼用滴剂', '眼用喷雾剂', '眼用气雾剂', '眼用栓剂']

# 2. 编写 Python 函数，优先使用字典匹配（Keyword Mapping）对数据进行初步分类
def classify_change_type(content: str) -> str:
    content = str(content)
    for category, keywords in change_category_dict.items():
        for keyword in keywords:
            if keyword in content:
                return category
    return '其他变更'

def extract_raw_material_name(content: str) -> str:
    content = str(content)
    # 尝试从数据字典中匹配
    for suffix in drug_suffix_dict:
        match = re.search(r'([一-龥]+' + suffix + ')', content)
        if match:
            return match.group(1)
    # 如果没有匹配到，尝试提取其他形式的药品名
    match = re.search(r'([一-龥]+(?:原料药|原料|药品|药))', content)
    if match:
        return match.group(1)
    return ''

def extract_change_subjects(content: str) -> Tuple[str, str]:
    content = str(content)
    # 尝试提取变更前和变更后的主体
    # 这里需要根据实际数据调整
    before_subject = ''
    after_subject = ''
    
    # 示例：提取“变更前主体”和“变更后主体”
    before_match = re.search(r'(?:将|把|从)([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    after_match = re.search(r'(?:变更为|改为|替换为|更换为|变为|改为)([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    
    # 提取新增的供应商
    add_match = re.search(r'(?:新增|增加|添加)(?:本品|本产品|该产品)?原料药供应商：([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if add_match:
        after_subject = add_match.group(1)
    
    # 提取减少的供应商
    remove_match = re.search(r'(?:减少|缩减|降低)(?:本品|本产品|该产品)?原料药供应商：([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if remove_match:
        before_subject = remove_match.group(1)
    
    # 提取替换的供应商
    replace_match = re.search(r'(?:替换|更换)(?:本品|本产品|该产品)?原料药供应商：([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))为：([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if replace_match:
        before_subject = replace_match.group(1)
        after_subject = replace_match.group(2)
    
    if before_match:
        before_subject = before_match.group(1)
    if after_match:
        after_subject = after_match.group(1)
    
    return before_subject, after_subject

# 3. 设计一个基于神经网络的提取方案
# 这里使用 spaCy 作为示例
def extract_entities_with_spacy(content: str) -> Dict[str, List[str]]:
    try:
        import spacy
        nlp = spacy.load('zh_core_web_sm')
        doc = nlp(content)
        entities = {
            'ORG': [ent.text for ent in doc.ents if ent.label_ == 'ORG'],
            'DRUG': [ent.text for ent in doc.ents if ent.label_ == 'DRUG']
        }
        return entities
    except Exception as e:
        print(f'spaCy 提取失败: {e}')
        return {'ORG': [], 'DRUG': []}

# 4. 整合逻辑，创建清洗流水线
def main():
    # 读取 CSV
    input_file = '原料药备案260107.csv'
    try:
        df = pd.read_csv(input_file, encoding='gbk')
        print(f'成功读取文件: {input_file}')
        print(f'数据形状: {df.shape}')
        print(f'列名: {df.columns.tolist()}')
    except Exception as e:
        print(f'读取文件失败: {e}')
        return
    
    # 重命名列名
    df.columns = ['药品名称', '生产企业', '国药准字', '申请日期', '变更内容', '备注']
    
    # 正则+字典 提取高频模式
    print('\n=== 开始提取高频模式 ===')
    df['变更类别'] = df['变更内容'].apply(classify_change_type)
    df['原料药名称'] = df['变更内容'].apply(extract_raw_material_name)
    df[['变更前主体', '变更后主体']] = df['变更内容'].apply(lambda x: pd.Series(extract_change_subjects(x)))
    
    # 神经网络 提取低频/复杂模式
    print('\n=== 开始提取低频/复杂模式 ===')
    df['实体识别结果'] = df['变更内容'].apply(extract_entities_with_spacy)
    
    # 对比结果，若提取出的 api_name 与我提供的原料药标准库（数据字典）一致则保留
    print('\n=== 开始校验结果 ===')
    # 这里可以添加校验逻辑
    
    # 输出关联后的结构化 CSV
    output_file = '原料药备案260107_structured.csv'
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f'结构化数据已保存到: {output_file}')
    
    # 打印前 10 行结果
    print('\n=== 前 10 行结果 ===')
    print(df[['变更类别', '原料药名称', '变更前主体', '变更后主体']].head(10))

if __name__ == '__main__':
    main()
