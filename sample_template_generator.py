import re
from typing import List, Dict, Tuple

# 您提供的备案内容示例
sample_texts = [
    "经审核，该备案申请符合《药品注册管理办法》（局令第28号）的相关规定，予以备案。每批原料进厂由省药品检验所进行检验合格后方可投料使用。",
    "试制样品二批经重庆市药品检验所复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意原料药甘露醇的原料药来源变更为：青岛明月海藻集团有限公司和广西南宁化学制药有限责任公司。",
    "试制样品两批经重庆市药品检验所复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意注射用甘草酸二铵的原料药来源变更为：山东金洋药业有限公司和许昌双马万通制药有限公司。",
    "试制样品一批经重庆市药品检验所复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意氟康唑氯化钠注射液的原料药来源由海南曼克星制药厂变更为上海三维制药有限公司。",
    "试制样品一批经重庆市药品检验所复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意氟罗沙星葡萄糖注射液的原料药来源由无锡市第二制药厂变更为：河南天方药业股份有限公司。",
    "试制样品一批经重庆市药品检验所复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意复方氯化钠注射液的原料药供应商厂家由自贡鸿鹤制药有限责任公司变更为山东肥城精制盐厂。",
    "试制样品一批经重庆市药品检验所复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意曲克芦丁氯化钠注射液的原料药来源由上海现代哈森(商丘)药业有限公司变更为：四川协力制药有限公司。",
    "试制样品一批经重庆市药品检验所复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意替硝唑注射液的原料药来源由大连光彩制药有限公司变更为：浙江苏泊尔制药有限公司。",
    "试制样品一批经重庆市药品检验所复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意氧氟沙星氯化钠注射液的原料药来源变更为：浙江普洛康裕制药有限公司。"
]

def analyze_template_patterns(texts: List[str]) -> Dict:
    """分析模板模式"""
    patterns = {}
    
    # 分析第一个文本（审核通过模板）
    first_text = texts[0]
    patterns['审核通过模板'] = {
        'pattern': r'经审核，该备案申请符合《药品注册管理办法》（局令第\d+号）的相关规定，予以备案。每批原料进厂由[^检验]+检验所进行检验合格后方可投料使用。',
        'variables': ['药品注册管理办法版本号', '检验所名称'],
        'example': first_text
    }
    
    # 分析其他文本（样品检验+原料来源变更模板）
    change_patterns = []
    for text in texts[1:]:
        # 提取样品批次
        batch_match = re.search(r'试制样品(\S+)批', text)
        batch = batch_match.group(1) if batch_match else None
        
        # 提取检验所
        lab_match = re.search(r'经([^药品]+药品检验所)', text)
        lab = lab_match.group(1) if lab_match else None
        
        # 提取药品名称
        drug_match = re.search(r'同意([^的]+)的原料药', text)
        drug = drug_match.group(1) if drug_match else None
        
        # 提取变更类型
        change_type_match = re.search(r'原料药(来源|供应商厂家)', text)
        change_type = change_type_match.group(1) if change_type_match else '来源'
        
        # 提取原厂家和新厂家
        if '由' in text and '变更为' in text:
            # 格式：由A变更为B
            factory_match = re.search(r'由([^变]+)变更为([^。]+)', text)
            if factory_match:
                old_factory = factory_match.group(1).strip()
                new_factory = factory_match.group(2).strip()
            else:
                old_factory = None
                new_factory = None
        else:
            # 格式：变更为B
            factory_match = re.search(r'变更为([^。]+)', text)
            old_factory = None
            new_factory = factory_match.group(1).strip() if factory_match else None
        
        change_patterns.append({
            'batch': batch,
            'lab': lab,
            'drug': drug,
            'change_type': change_type,
            'old_factory': old_factory,
            'new_factory': new_factory,
            'text': text
        })
    
    # 生成通用模板
    patterns['样品检验变更模板'] = {
        'pattern': r'试制样品([一二三两]*)批经([^药品]+药品检验所)复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意([^的]+)的原料药(来源|供应商厂家)(?:由([^变]+))?变更为：([^。]+)。',
        'variables': ['样品批次', '检验所名称', '药品名称', '变更类型', '原厂家', '新厂家'],
        'examples': change_patterns
    }
    
    return patterns

def generate_template_code(patterns: Dict) -> str:
    """生成模板代码"""
    code = '''# 原料药备案模板识别器
import re
from typing import Dict, Optional, Tuple

class DrugFilingTemplateRecognizer:
    """原料药备案模板识别器"""
    
    def __init__(self):
        # 审核通过模板
        self.approval_pattern = re.compile(
            r'经审核，该备案申请符合《药品注册管理办法》（局令第(\\d+)号）的相关规定，予以备案。每批原料进厂由([^检验]+检验所)进行检验合格后方可投料使用。'
        )
        
        # 样品检验变更模板
        self.sample_change_pattern = re.compile(
            r'试制样品([一二三两]*)批经([^药品]+药品检验所)复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意([^的]+)的原料药(来源|供应商厂家)(?:由([^变]+))?变更为：([^。]+)。'
        )
    
    def recognize_approval_template(self, text: str) -> Optional[Dict]:
        """识别审核通过模板"""
        match = self.approval_pattern.search(text)
        if match:
            return {
                'template_type': '审核通过',
                'regulation_version': match.group(1),
                'inspection_lab': match.group(2),
                'content': text
            }
        return None
    
    def recognize_sample_change_template(self, text: str) -> Optional[Dict]:
        """识别样品检验变更模板"""
        match = self.sample_change_pattern.search(text)
        if match:
            return {
                'template_type': '样品检验变更',
                'sample_batch': match.group(1),
                'inspection_lab': match.group(2),
                'drug_name': match.group(3),
                'change_type': match.group(4),
                'old_factory': match.group(5) if match.group(5) else None,
                'new_factory': match.group(6),
                'content': text
            }
        return None
    
    def recognize_all_templates(self, text: str) -> Dict:
        """识别所有模板"""
        result = {'recognized': False}
        
        # 尝试识别审核通过模板
        approval_result = self.recognize_approval_template(text)
        if approval_result:
            result.update(approval_result)
            result['recognized'] = True
            return result
        
        # 尝试识别样品检验变更模板
        sample_result = self.recognize_sample_change_template(text)
        if sample_result:
            result.update(sample_result)
            result['recognized'] = True
            return result
        
        return result
    
    def extract_key_information(self, text: str) -> Dict:
        """提取关键信息"""
        template_result = self.recognize_all_templates(text)
        
        if template_result['recognized']:
            if template_result['template_type'] == '审核通过':
                return {
                    '变更类型': '审核通过',
                    '药品名称': None,
                    '原料厂家': template_result['inspection_lab'],
                    '备注': f"符合药品注册管理办法第{template_result['regulation_version']}号规定"
                }
            elif template_result['template_type'] == '样品检验变更':
                return {
                    '变更类型': '替换',
                    '药品名称': template_result['drug_name'],
                    '原料厂家': template_result['new_factory'],
                    '原厂家': template_result['old_factory'],
                    '检验批次': template_result['sample_batch'],
                    '检验机构': template_result['inspection_lab'],
                    '备注': f"{template_result['sample_batch']}批样品经{template_result['inspection_lab']}检验合格"
                }
        
        return {'变更类型': '其他', '药品名称': None, '原料厂家': None}

# 使用示例
def test_templates():
    recognizer = DrugFilingTemplateRecognizer()
    
    # 测试文本
    test_texts = [
        "经审核，该备案申请符合《药品注册管理办法》（局令第28号）的相关规定，予以备案。每批原料进厂由省药品检验所进行检验合格后方可投料使用。",
        "试制样品二批经重庆市药品检验所复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意原料药甘露醇的原料药来源变更为：青岛明月海藻集团有限公司和广西南宁化学制药有限责任公司。",
        "试制样品一批经重庆市药品检验所复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意氟康唑氯化钠注射液的原料药来源由海南曼克星制药厂变更为上海三维制药有限公司。"
    ]
    
    for i, text in enumerate(test_texts, 1):
        print(f"\\n=== 测试文本 {i} ===")
        print(f"原文: {text}")
        
        result = recognizer.recognize_all_templates(text)
        print(f"识别结果: {result}")
        
        key_info = recognizer.extract_key_information(text)
        print(f"关键信息: {key_info}")

if __name__ == "__main__":
    test_templates()
'''
    return code

def generate_template_documentation(patterns: Dict) -> str:
    """生成模板文档"""
    doc = """# 原料药备案模板文档

## 概述
基于提供的备案内容示例，识别出两种主要模板模式：审核通过模板和样品检验变更模板。

## 模板1：审核通过模板

### 模式结构
```
经审核，该备案申请符合《药品注册管理办法》（局令第{版本号}号）的相关规定，予以备案。每批原料进厂由{检验所}进行检验合格后方可投料使用。
```

### 变量提取
- **版本号**: 药品注册管理办法的版本号
- **检验所**: 负责检验的药品检验所名称

### 示例
"""
    
    doc += f'```\n{patterns["审核通过模板"]["example"]}\n```\n\n'
    
    doc += """## 模板2：样品检验变更模板

### 模式结构
```
试制样品{批次}批经{检验所}复核检验符合要求，按照国家有关规定，经对企业申报资料进行审查，同意{药品名称}的原料药{变更类型}(由{原厂家})?变更为：{新厂家}。
```

### 变量提取
- **批次**: 样品批次（一、二、三、两）
- **检验所**: 负责复核检验的药品检验所
- **药品名称**: 涉及的药品名称
- **变更类型**: 来源 或 供应商厂家
- **原厂家**: 原供应商（可选）
- **新厂家**: 新供应商

### 示例\n"""
    
    for i, example in enumerate(patterns['样品检验变更模板']['examples'], 1):
        doc += f'**示例 {i}:**\n'
        doc += f'```\n{example["text"]}\n```\n'
        doc += f'- 批次: {example["batch"]}\n'
        doc += f'- 检验所: {example["lab"]}\n'
        doc += f'- 药品名称: {example["drug"]}\n'
        doc += f'- 变更类型: {example["change_type"]}\n'
        doc += f'- 原厂家: {example["old_factory"] or "无"}\n'
        doc += f'- 新厂家: {example["new_factory"]}\n\n'
    
    return doc

def main():
    # 分析模板模式
    patterns = analyze_template_patterns(sample_texts)
    
    # 生成模板代码
    template_code = generate_template_code(patterns)
    
    # 生成模板文档
    template_doc = generate_template_documentation(patterns)
    
    # 保存模板代码
    with open('D:\\youliaotest\\drug_filing_template_recognizer.py', 'w', encoding='utf-8') as f:
        f.write(template_code)
    
    # 保存模板文档
    with open('D:\\youliaotest\\模板文档.md', 'w', encoding='utf-8') as f:
        f.write(template_doc)
    
    # 输出分析结果
    print("=== 模板分析结果 ===")
    print(f"识别到 {len(patterns)} 种模板模式")
    
    for template_name, template_info in patterns.items():
        print(f"\n**{template_name}**")
        print(f"模式: {template_info['pattern']}")
        print(f"变量: {', '.join(template_info['variables'])}")
        if 'example' in template_info:
            print(f"示例: {template_info['example']}")
        else:
            print(f"示例数: {len(template_info['examples'])}")
    
    print(f"\n模板代码已保存到: D:\\youliaotest\\drug_filing_template_recognizer.py")
    print(f"模板文档已保存到: D:\\youliaotest\\模板文档.md")

if __name__ == "__main__":
    main()