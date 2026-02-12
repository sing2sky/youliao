# 原料药备案模板识别器
import re
from typing import Dict, Optional, Tuple

class DrugFilingTemplateRecognizer:
    """原料药备案模板识别器"""
    
    def __init__(self):
        # 审核通过模板
        self.approval_pattern = re.compile(
            r'经审核，该备案申请符合《药品注册管理办法》（局令第(\d+)号）的相关规定，予以备案。每批原料进厂由([^检验]+检验所)进行检验合格后方可投料使用。'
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
        print(f"\n=== 测试文本 {i} ===")
        print(f"原文: {text}")
        
        result = recognizer.recognize_all_templates(text)
        print(f"识别结果: {result}")
        
        key_info = recognizer.extract_key_information(text)
        print(f"关键信息: {key_info}")

if __name__ == "__main__":
    test_templates()
