import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import pickle
from pathlib import Path
import re
from datetime import datetime

# 设置中文字体和样式
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

class VectorAnalysisCharts:
    """基于向量数据库的多角度图表生成器"""
    
    def __init__(self):
        self.data = None
        self.embeddings = None
        self.content_column = None
        
    def load_data(self):
        """加载向量数据库数据"""
        data_file = 'filing_simple_data.pkl'
        
        if not Path(data_file).exists():
            print("❌ 数据文件不存在")
            return False
            
        with open(data_file, 'rb') as f:
            saved_data = pickle.load(f)
        
        self.data = saved_data['data']
        self.embeddings = saved_data['embeddings']
        self.content_column = saved_data.get('content_column', '原始内容')
        
        print(f"✅ 数据加载成功: {len(self.data)} 条记录")
        return True
    
    def extract_geographic_info(self, text):
        """提取地理信息（省份）"""
        # 常见省份列表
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
        # 常见药品名称模式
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
    
    def create_comprehensive_dashboard(self):
        """创建综合仪表板图表"""
        print("🚀 生成综合仪表板图表...")
        
        # 创建大图
        fig = plt.figure(figsize=(20, 16))
        
        # 1. 变更类型分布（左上）
        ax1 = plt.subplot2grid((3, 3), (0, 0))
        self._create_change_type_chart(ax1)
        
        # 2. 供应商地域分布（中上）
        ax2 = plt.subplot2grid((3, 3), (0, 1))
        self._create_geographic_distribution_chart(ax2)
        
        # 3. 主要药品分布（右上）
        ax3 = plt.subplot2grid((3, 3), (0, 2))
        self._create_drug_distribution_chart(ax3)
        
        # 4. 供应商排名（左下）
        ax4 = plt.subplot2grid((3, 3), (1, 0), colspan=2)
        self._create_supplier_ranking_chart(ax4)
        
        # 5. 数据质量分析（中下）
        ax5 = plt.subplot2grid((3, 3), (1, 2))
        self._create_data_quality_chart(ax5)
        
        # 6. 时间趋势分析（右下）
        ax6 = plt.subplot2grid((3, 3), (2, 0), colspan=3)
        self._create_temporal_trend_chart(ax6)
        
        plt.tight_layout()
        plt.savefig('comprehensive_dashboard.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("✅ 综合仪表板图表已保存")
    
    def _create_change_type_chart(self, ax):
        """创建变更类型分布图表"""
        if '清洗后_变更类型' not in self.data.columns:
            ax.text(0.5, 0.5, '无变更类型数据', ha='center', va='center', transform=ax.transAxes)
            ax.set_title('变更类型分布')
            return
        
        change_types = self.data['清洗后_变更类型'].dropna()
        if len(change_types) == 0:
            ax.text(0.5, 0.5, '变更类型数据为空', ha='center', va='center', transform=ax.transAxes)
            ax.set_title('变更类型分布')
            return
        
        type_counts = change_types.value_counts()
        
        # 饼图
        ax.pie(type_counts.values, labels=type_counts.index, autopct='%1.1f%%', startangle=90)
        ax.set_title('变更类型分布', fontsize=12, fontweight='bold')
    
    def _create_geographic_distribution_chart(self, ax):
        """创建地理分布图表"""
        # 从新厂家字段提取地理信息
        provinces = []
        for idx, row in self.data.iterrows():
            if '清洗后_新厂家' in row and not pd.isna(row['清洗后_新厂家']):
                supplier_text = str(row['清洗后_新厂家'])
                found_provinces = self.extract_geographic_info(supplier_text)
                provinces.extend(found_provinces)
        
        if not provinces:
            ax.text(0.5, 0.5, '无地理信息数据', ha='center', va='center', transform=ax.transAxes)
            ax.set_title('供应商地域分布')
            return
        
        province_counts = Counter(provinces)
        top_provinces = province_counts.most_common(10)
        
        provinces, counts = zip(*top_provinces)
        ax.barh(provinces, counts, color='lightcoral')
        ax.set_xlabel('出现次数')
        ax.set_title('供应商地域分布（前10名）', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
    
    def _create_drug_distribution_chart(self, ax):
        """创建药品分布图表"""
        # 提取药品名称
        drug_names = []
        for idx, row in self.data.iterrows():
            content = str(row[self.content_column])
            found_drugs = self.extract_drug_names(content)
            drug_names.extend(found_drugs)
        
        if not drug_names:
            ax.text(0.5, 0.5, '无药品名称数据', ha='center', va='center', transform=ax.transAxes)
            ax.set_title('主要药品分布')
            return
        
        drug_counts = Counter(drug_names)
        top_drugs = drug_counts.most_common(8)
        
        drugs, counts = zip(*top_drugs)
        ax.bar(range(len(drugs)), counts, color='lightgreen')
        ax.set_xticks(range(len(drugs)))
        ax.set_xticklabels(drugs, rotation=45, ha='right')
        ax.set_ylabel('出现次数')
        ax.set_title('主要药品分布（前8名）', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
    
    def _create_supplier_ranking_chart(self, ax):
        """创建供应商排名图表"""
        # 提取供应商信息
        suppliers = []
        for idx, row in self.data.iterrows():
            if '清洗后_新厂家' in row and not pd.isna(row['清洗后_新厂家']):
                supplier_text = str(row['清洗后_新厂家'])
                # 简单的供应商提取（以逗号分割）
                if '，' in supplier_text:
                    parts = supplier_text.split('，')
                    suppliers.extend([p.strip() for p in parts if len(p.strip()) > 2])
                else:
                    suppliers.append(supplier_text.strip())
        
        if not suppliers:
            ax.text(0.5, 0.5, '无供应商数据', ha='center', va='center', transform=ax.transAxes)
            ax.set_title('供应商排名')
            return
        
        supplier_counts = Counter(suppliers)
        top_suppliers = supplier_counts.most_common(15)
        
        suppliers, counts = zip(*top_suppliers)
        ax.barh(range(len(suppliers)), counts, color='skyblue')
        ax.set_yticks(range(len(suppliers)))
        ax.set_yticklabels(suppliers)
        ax.set_xlabel('出现次数')
        ax.set_title('供应商排名（前15名）', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
    
    def _create_data_quality_chart(self, ax):
        """创建数据质量分析图表"""
        # 计算各字段的填充率
        fields = ['清洗后_变更类型', '清洗后_原料名称', '清洗后_原厂家', '清洗后_新厂家']
        fill_rates = []
        field_names = []
        
        for field in fields:
            if field in self.data.columns:
                fill_rate = self.data[field].notna().sum() / len(self.data) * 100
                fill_rates.append(fill_rate)
                field_names.append(field.replace('清洗后_', ''))
        
        if not fill_rates:
            ax.text(0.5, 0.5, '无数据质量信息', ha='center', va='center', transform=ax.transAxes)
            ax.set_title('数据质量分析')
            return
        
        # 水平条形图
        bars = ax.barh(range(len(fill_rates)), fill_rates, color='lightblue')
        ax.set_yticks(range(len(fill_rates)))
        ax.set_yticklabels(field_names)
        ax.set_xlabel('填充率 (%)')
        ax.set_title('数据质量分析', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # 在条形上添加数值标签
        for i, (bar, rate) in enumerate(zip(bars, fill_rates)):
            ax.text(rate + 1, i, f'{rate:.1f}%', va='center')
    
    def _create_temporal_trend_chart(self, ax):
        """创建时间趋势图表"""
        # 尝试从日期字段提取时间信息
        date_columns = [col for col in self.data.columns if '日期' in col or 'date' in col.lower()]
        
        if not date_columns:
            # 尝试从原始内容中提取日期
            dates = []
            date_pattern = r'(\d{4})[/年](\d{1,2})[/月](\d{1,2})[日]?'
            
            for idx, row in self.data.iterrows():
                content = str(row[self.content_column])
                matches = re.findall(date_pattern, content)
                if matches:
                    dates.append(matches[0])  # 取第一个匹配的日期
            
            if not dates:
                ax.text(0.5, 0.5, '无时间趋势数据', ha='center', va='center', transform=ax.transAxes)
                ax.set_title('时间趋势分析')
                return
            
            # 简单的年份统计
            years = [int(date[0]) for date in dates if 2000 <= int(date[0]) <= 2026]
            if not years:
                ax.text(0.5, 0.5, '无有效年份数据', ha='center', va='center', transform=ax.transAxes)
                ax.set_title('时间趋势分析')
                return
            
            year_counts = Counter(years)
            sorted_years = sorted(year_counts.items())
            
            if len(sorted_years) > 1:
                years, counts = zip(*sorted_years)
                ax.plot(years, counts, marker='o', linewidth=2, markersize=6)
                ax.set_xlabel('年份')
                ax.set_ylabel('记录数量')
                ax.set_title('时间趋势分析', fontsize=12, fontweight='bold')
                ax.grid(True, alpha=0.3)
            else:
                ax.text(0.5, 0.5, '数据点不足', ha='center', va='center', transform=ax.transAxes)
                ax.set_title('时间趋势分析')
        
    def generate_individual_charts(self):
        """生成单独的图表"""
        print("📊 生成单独的分析图表...")
        
        # 1. 变更类型详细分析
        self._generate_change_type_analysis()
        
        # 2. 供应商详细分析
        self._generate_supplier_analysis()
        
        # 3. 药品品种分析
        self._generate_drug_analysis()
        
        print("✅ 所有单独图表已生成")
    
    def _generate_change_type_analysis(self):
        """生成变更类型详细分析图表"""
        if '清洗后_变更类型' not in self.data.columns:
            return
        
        change_types = self.data['清洗后_变更类型'].dropna()
        if len(change_types) == 0:
            return
        
        type_counts = change_types.value_counts()
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # 柱状图
        ax1.bar(type_counts.index, type_counts.values, color='lightblue')
        ax1.set_xlabel('变更类型')
        ax1.set_ylabel('数量')
        ax1.set_title('变更类型分布')
        ax1.tick_params(axis='x', rotation=45)
        
        # 饼图
        ax2.pie(type_counts.values, labels=type_counts.index, autopct='%1.1f%%')
        ax2.set_title('变更类型占比')
        
        plt.tight_layout()
        plt.savefig('change_type_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def _generate_supplier_analysis(self):
        """生成供应商详细分析图表"""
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
        top_suppliers = supplier_counts.most_common(20)
        
        fig, ax = plt.subplots(figsize=(12, 8))
        suppliers, counts = zip(*top_suppliers)
        
        ax.barh(range(len(suppliers)), counts, color='lightgreen')
        ax.set_yticks(range(len(suppliers)))
        ax.set_yticklabels(suppliers)
        ax.set_xlabel('出现次数')
        ax.set_title('供应商排名（前20名）')
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('supplier_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def _generate_drug_analysis(self):
        """生成药品品种分析图表"""
        drug_names = []
        for idx, row in self.data.iterrows():
            content = str(row[self.content_column])
            found_drugs = self.extract_drug_names(content)
            drug_names.extend(found_drugs)
        
        if not drug_names:
            return
        
        drug_counts = Counter(drug_names)
        top_drugs = drug_counts.most_common(15)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        drugs, counts = zip(*top_drugs)
        
        ax.bar(range(len(drugs)), counts, color='lightcoral')
        ax.set_xticks(range(len(drugs)))
        ax.set_xticklabels(drugs, rotation=45, ha='right')
        ax.set_ylabel('出现次数')
        ax.set_title('主要药品品种分布（前15名）')
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('drug_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()

def main():
    """主函数"""
    print("🚀 向量数据库图表生成器启动")
    print("=" * 60)
    
    # 初始化图表生成器
    chart_generator = VectorAnalysisCharts()
    
    # 加载数据
    if not chart_generator.load_data():
        print("❌ 数据加载失败，程序退出")
        return
    
    # 生成综合仪表板
    print("\n📈 生成综合仪表板...")
    chart_generator.create_comprehensive_dashboard()
    
    # 生成单独图表
    print("\n📊 生成详细分析图表...")
    chart_generator.generate_individual_charts()
    
    print("\n" + "=" * 60)
    print("✅ 图表生成完成！")
    print("📁 生成的图表文件:")
    print("   - comprehensive_dashboard.png (综合仪表板)")
    print("   - change_type_analysis.png (变更类型分析)")
    print("   - supplier_analysis.png (供应商分析)")
    print("   - drug_analysis.png (药品品种分析)")
    print("\n💡 分析角度总结:")
    print("   1. 变更类型分布 - 了解备案变更的主要类型")
    print("   2. 供应商地域分布 - 分析供应商的地理集中度")
    print("   3. 药品品种分布 - 识别常用原料药品种")
    print("   4. 供应商排名 - 了解主要供应商的市场份额")
    print("   5. 数据质量分析 - 评估数据完整性")
    print("   6. 时间趋势分析 - 观察备案变化的时间规律")

if __name__ == "__main__":
    main()