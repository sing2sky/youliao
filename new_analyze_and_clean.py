import pandas as pd
import re
from typing import Tuple

# 定义数据字典
change_type_dict = {
    '增加': ['新增', '增加', '添加', '扩充', '拓展'],
    '替换': ['替换', '更换', '变更', '改为', '变更为'],
    '减少': ['减少', '缩减', '降低', '取消', '终止']
}

drug_suffix_dict = ['胶囊', '片', '注射液', '颗粒', '粉', '剂', '膏', '液', '油', '水', '丸', '散', '丹', '酒', '茶', '露', '糖浆', '合剂', '口服液', '喷雾剂', '气雾剂', '栓剂', '软膏', '乳膏', '凝胶', '贴剂', '膜剂', '滴耳液', '滴鼻液', '滴眼剂', '眼膏', '眼用凝胶', '眼用软膏', '眼用膜剂', '眼用贴剂', '眼用滴剂', '眼用喷雾剂', '眼用气雾剂', '眼用栓剂']

# 编写 Python 函数，优先使用字典匹配（Keyword Mapping）对数据进行初步分类
def classify_change_type(content: str) -> str:
    content = str(content)
    for change_type, keywords in change_type_dict.items():
        for keyword in keywords:
            if keyword in content:
                return change_type
    return '其他'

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

def extract_raw_material_factory(content: str) -> str:
    content = str(content)
    # 尝试提取厂家名称
    # 匹配“”里的内容
    match = re.search(r'“([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))”', content)
    if match:
        return match.group(1)
    # 匹配“：”后面的内容
    match = re.search(r'：([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if match:
        return match.group(1)
    # 匹配“为：”后面的内容
    match = re.search(r'为：([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if match:
        return match.group(1)
    # 匹配“为”后面的内容
    match = re.search(r'为([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if match:
        return match.group(1)
    # 匹配“为”前面的内容
    match = re.search(r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))为', content)
    if match:
        return match.group(1)
    # 匹配“供应商：”后面的内容
    match = re.search(r'供应商：([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if match:
        return match.group(1)
    # 匹配“为”前面的内容（带空格）
    match = re.search(r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股)) 为', content)
    if match:
        return match.group(1)
    # 匹配“为”前面的内容（带多个空格）
    match = re.search(r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))\s+为', content)
    if match:
        return match.group(1)
    # 匹配“——”后面的内容
    match = re.search(r'——([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if match:
        return match.group(1)
    # 匹配“由”后面的内容
    match = re.search(r'由([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if match:
        return match.group(1)
    # 匹配“和”连接的多个厂家
    match = re.search(r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))和([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if match:
        return match.group(1) + '和' + match.group(2)
    # 匹配“和”前面的内容（带空格）
    match = re.search(r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股)) 和', content)
    if match:
        return match.group(1)
    # 匹配“和”后面的内容（带空格）
    match = re.search(r'和([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if match:
        return match.group(1)
    # 匹配“和”连接的多个厂家（带空格）
    match = re.search(r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股)) 和 ([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if match:
        return match.group(1) + '和' + match.group(2)
    # 匹配完整的公司名称（更精确）
    match = re.search(r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', content)
    if match:
        return match.group(1)
    return ''

# 主函数
def main():
    try:
        # 读取CSV文件
        df = pd.read_csv('D:\\youliaotest\\原料药备案260107.csv', encoding='GBK')
        
        # 打印列名
        print('列名:', df.columns.tolist())
        
        # 应用分类函数
        df['变更类型'] = df.iloc[:, 4].apply(classify_change_type)
        
        # 提取原料名称
        df['原料名称'] = df.iloc[:, 4].apply(extract_raw_material_name)
        
        # 提取原料厂家
        df['原料厂家'] = df.iloc[:, 4].apply(extract_raw_material_factory)
        
        # 增加变更前后状态列
        df['变更前状态'] = df.iloc[:, 4].apply(lambda x: '变更前' if '变更' in str(x) or '更换' in str(x) or '改为' in str(x) or '变更为' in str(x) else '无')
        df['变更后状态'] = df.iloc[:, 4].apply(lambda x: '变更后' if '变更' in str(x) or '更换' in str(x) or '改为' in str(x) or '变更为' in str(x) else '无')
        
        # 增加替换原因总结列
        df['替换原因'] = df.iloc[:, 4].apply(lambda x: '按照《药品说明书和标签管理规定》要求' if '按照《药品说明书和标签管理规定》' in str(x) or '按照《药品说明书和标签管理规定》（国家食品药品监督管理局令第24号）的要求' in str(x) else '无')
        
        # 保存清洗后的数据
        output_file = 'D:\\youliaotest\\清洗后的原料药备案260107.csv'
        df.to_csv(output_file, index=False, encoding='GBK')
        
        print(f'数据清洗完成，已保存到 {output_file}')
    except Exception as e:
        print(f'发生错误：{e}')

if __name__ == '__main__':
    main()