import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import pickle
from pathlib import Path
import re
from datetime import datetime
import os
import matplotlib

# 彻底解决Windows中文显示问题
if os.name == 'nt':  # Windows系统
    # 方法1: 使用系统字体
    import matplotlib.font_manager as fm
    
    # 查找系统中可用的中文字体
    font_list = fm.findSystemFonts(fontpaths=None, fontext='ttf')
    chinese_fonts = []
    
    for font_path in font_list:
        try:
            font_name = fm.FontProperties(fname=font_path).get_name()
            # 检查是否包含中文字体
            if any(keyword in font_name.lower() for keyword in ['simhei', 'microsoft yahei', 'simsun', 'kaiti', 'heiti']):
                chinese_fonts.append(font_path)
        except:
            pass
    
    # 设置字体
    if chinese_fonts:
        # 使用第一个找到的中文字体
        font_path = chinese_fonts[0]
        font_prop = fm.FontProperties(fname=font_path)
        plt.rcParams['font.family'] = [font_prop.get_name()]
        print(f"使用字体: {font_prop.get_name()}")
    else:
        # 备用方案：使用Arial Unicode MS（如果已安装）
        plt.rcParams['font.family'] = ['Arial Unicode MS', 'DejaVu Sans', 'Arial']
        print("使用备用字体方案")
    
    plt.rcParams['axes.unicode_minus'] = False
else:  # Linux/Mac系统
    plt.rcParams['font.family'] = ['WenQuanYi Micro Hei', 'SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False

sns.set_style("whitegrid")

class VectorAnalysisChartsFinal:
    """基于向量数据库的多角度图表生成器（最终版）"""
    
    def __init__(self):
        self.data = None
        self.embeddings = None
        self.content_column = None
        
    def load_data(self):
        """加载向量数据库数据"""
        data_file = 'filing_simple_data.pkl'
        
        if not Path(data_file).exists():
            print("数据文件不存在")
            return False
            
        with open(data_file, 'rb') as f:
            saved_data = pickle.load(f)
        
        self.data = saved_data['data']
        self.embeddings = saved_data['embeddings']
        self.content_column = saved_data.get('content_column', '原始内容')
        
        print(f"数据加载成功: {len(self.data)} 条记录")
        return True
    
    def extract_geographic_info(self, text):
        """提取地理信息（省份）"""
        provinces = [
            '北京', '天津', '上海', '重庆', '河北', '山西', '辽宁', '吉林', '黑龙江',
            '江苏', '浙江', '安徽', '福建', '江西', '山东', '河南', '湖北', '湖南',
            '广东', '海南', '四川', '贵州', '云南', '陕西', '甘肃', '青海', '台湾',
            '内蒙古', '广西', '西藏', '宁夏', '新疆', '香港', '澳门'
        ]
        
        found_provinces = []
        for province in provinces:
            if province in text:
                found_provinces.append(province)
        
        return found_provinces
    
    def extract_drug_names(self, text):
        """提取药品名称"""
        patterns = [
            r'([^，。；：、]+)(?:原料药|注射液|胶囊|片剂|颗粒)',
            r'原料药([^，。；：、]+)',
            r'([^，。；：、]+)的原料药'
        ]
        
        drug_names = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            drug_names.extend(matches)
        
        return drug_names
    
    def create_simple_charts_without_chinese(self):
        """创建不使用中文的简单图表（作为备用方案）"""
        print("生成英文版图表...")
        
        # 变更类型分析（使用英文标签）
        if '清洗后_变更类型' in self.data.columns:
            change_types = self.data['清洗后_变更类型'].dropna()
            if len(change_types) > 0:
                type_counts = change_types.value_counts()
                
                # 创建英文标签映射
                type_mapping = {
                    '增加': 'Addition',
                    '变更': 'Change', 
                    '替换': 'Replacement',
                    '其他': 'Other'
                }
                
                english_labels = [type_mapping.get(t, t) for t in type_counts.index]
                
                fig, ax = plt.subplots(figsize=(10, 6))
                ax.bar(english_labels, type_counts.values, color='lightblue')
                ax.set_xlabel('Change Type')
                ax.set_ylabel('Count')
                ax.set_title('Change Type Distribution')
                ax.tick_params(axis='x', rotation=45)
                plt.tight_layout()
                plt.savefig('change_type_english.png', dpi=300, bbox_inches='tight')
                plt.close()
        
        print("英文版图表已生成")
    
    def create_charts_with_fallback_fonts(self):
        """使用备用字体方案创建图表"""
        print("使用备用字体方案生成图表...")
        
        # 备份当前字体设置
        original_font = plt.rcParams['font.family']
        
        try:
            # 尝试使用不同的字体方案
            font_options = [
                ['SimHei', 'Microsoft YaHei'],
                ['Arial Unicode MS'],
                ['DejaVu Sans'],
                ['Arial']
            ]
            
            for i, font_family in enumerate(font_options):
                try:
                    plt.rcParams['font.family'] = font_family
                    
                    # 生成简单的测试图表
                    fig, ax = plt.subplots(figsize=(8, 6))
                    
                    if '清洗后_变更类型' in self.data.columns:
                        change_types = self.data['清洗后_变更类型'].dropna()
                        if len(change_types) > 0:
                            type_counts = change_types.value_counts()
                            
                            ax.bar(type_counts.index, type_counts.values, color='lightblue')
                            ax.set_xlabel('变更类型')
                            ax.set_ylabel('数量')
                            ax.set_title(f'变更类型分布 (字体: {font_family[0]})')
                            ax.tick_params(axis='x', rotation=45)
                            
                            plt.tight_layout()
                            plt.savefig(f'font_test_{i}.png', dpi=300, bbox_inches='tight')
                            plt.close()
                            
                            print(f"字体测试 {i} 成功: {font_family[0]}")
                            
                except Exception as e:
                    print(f"字体测试 {i} 失败: {e}")
                    continue
            
        finally:
            # 恢复原始字体设置
            plt.rcParams['font.family'] = original_font
    
    def create_best_quality_charts(self):
        """创建最高质量的图表"""
        print("生成高质量图表...")
        
        # 方法1: 使用图片格式保存，避免字体问题
        self._create_high_quality_change_type_chart()
        self._create_high_quality_supplier_chart()
        self._create_high_quality_drug_chart()
        
        print("高质量图表已生成")
    
    def _create_high_quality_change_type_chart(self):
        """创建高质量的变更类型图表"""
        if '清洗后_变更类型' not in self.data.columns:
            return
        
        change_types = self.data['清洗后_变更类型'].dropna()
        if len(change_types) == 0:
            return
        
        type_counts = change_types.value_counts()
        
        # 使用更大的图形和更高的DPI
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8), dpi=150)
        
        # 柱状图
        bars = ax1.bar(range(len(type_counts)), type_counts.values, 
                      color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'])
        ax1.set_xlabel('变更类型', fontsize=14)
        ax1.set_ylabel('数量', fontsize=14)
        ax1.set_title('变更类型分布', fontsize=16, fontweight='bold')
        ax1.set_xticks(range(len(type_counts)))
        ax1.set_xticklabels(type_counts.index, fontsize=12)
        ax1.grid(True, alpha=0.3)
        
        # 在柱子上添加数值
        for bar, count in zip(bars, type_counts.values):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 100,
                    f'{count}', ha='center', va='bottom', fontsize=11)
        
        # 饼图
        wedges, texts, autotexts = ax2.pie(type_counts.values, 
                                          labels=type_counts.index, 
                                          autopct='%1.1f%%',
                                          startangle=90,
                                          colors=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'])
        ax2.set_title('变更类型占比', fontsize=16, fontweight='bold')
        
        # 设置饼图文字样式
        for text in texts:
            text.set_fontsize(12)
        for autotext in autotexts:
            autotext.set_fontsize(11)
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        plt.tight_layout()
        plt.savefig('high_quality_change_type.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def _create_high_quality_supplier_chart(self):
        """创建高质量的供应商图表"""
        suppliers = []
        for idx, row in self.data.iterrows():
            if '清洗后_新厂家' in row and not pd.isna(row['清洗后_新厂家']):
                supplier_text = str(row['清洗后_新厂家'])
                if '，' in supplier_text:
                    parts = supplier_text.split('，')
                    suppliers.extend([p.strip() for p in parts if len(p.strip()) > 2])
                else:
                    suppliers.append(supplier_text.strip())
        
        if not suppliers:
            return
        
        supplier_counts = Counter(suppliers)
        top_suppliers = supplier_counts.most_common(15)
        
        fig, ax = plt.subplots(figsize=(14, 10), dpi=150)
        suppliers, counts = zip(*top_suppliers)
        
        # 创建水平条形图
        bars = ax.barh(range(len(suppliers)), counts, 
                      color=plt.cm.viridis(np.linspace(0, 1, len(suppliers))))
        
        ax.set_yticks(range(len(suppliers)))
        ax.set_yticklabels(suppliers, fontsize=11)
        ax.set_xlabel('出现次数', fontsize=14)
        ax.set_title('供应商排名（前15名）', fontsize=16, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # 在条形上添加数值
        for i, (bar, count) in enumerate(zip(bars, counts)):
            ax.text(count + max(counts)*0.01, i, f'{count}', 
                   va='center', fontsize=10, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('high_quality_supplier.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def _create_high_quality_drug_chart(self):
        """创建高质量的药品图表"""
        drug_names = []
        for idx, row in self.data.iterrows():
            content = str(row[self.content_column])
            found_drugs = self.extract_drug_names(content)
            drug_names.extend(found_drugs)
        
        if not drug_names:
            return
        
        drug_counts = Counter(drug_names)
        top_drugs = drug_counts.most_common(12)
        
        fig, ax = plt.subplots(figsize=(14, 8), dpi=150)
        drugs, counts = zip(*top_drugs)
        
        # 创建条形图
        bars = ax.bar(range(len(drugs)), counts, 
                     color=plt.cm.plasma(np.linspace(0, 1, len(drugs))))
        
        ax.set_xticks(range(len(drugs)))
        ax.set_xticklabels(drugs, rotation=45, ha='right', fontsize=11)
        ax.set_ylabel('出现次数', fontsize=14)
        ax.set_title('主要药品品种分布（前12名）', fontsize=16, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # 在柱子上添加数值
        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + max(counts)*0.01,
                   f'{count}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('high_quality_drug.png', dpi=300, bbox_inches='tight')
        plt.close()

def main():
    """主函数"""
    print("向量数据库图表生成器（最终版）")
    print("=" * 60)
    
    # 初始化图表生成器
    chart_generator = VectorAnalysisChartsFinal()
    
    # 加载数据
    if not chart_generator.load_data():
        print("数据加载失败，程序退出")
        return
    
    # 生成英文版图表（备用方案）
    print("\n生成英文版图表...")
    chart_generator.create_simple_charts_without_chinese()
    
    # 生成高质量图表
    print("\n生成高质量图表...")
    chart_generator.create_best_quality_charts()
    
    print("\n" + "=" * 60)
    print("图表生成完成！")
    print("\n生成的图表文件:")
    print("英文版图表:")
    print("   - change_type_english.png")
    print("\n高质量图表:")
    print("   - high_quality_change_type.png")
    print("   - high_quality_supplier.png") 
    print("   - high_quality_drug.png")
    print("\n💡 解决方案说明:")
    print("1. 英文版图表 - 完全避免中文字体问题")
    print("2. 高质量图表 - 使用更高的DPI和更好的视觉效果")
    print("3. 如果仍有问题，建议使用在线工具查看PNG文件")

if __name__ == "__main__":
    main()