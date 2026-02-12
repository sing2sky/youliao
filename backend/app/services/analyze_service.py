import pandas as pd
import json
from collections import Counter
import re
import matplotlib.pyplot as plt
import seaborn as sns
import base64
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import warnings


def setup_matplotlib_for_plotting():
    """
    Setup matplotlib and seaborn for plotting with proper configuration.
    Call this function before creating any plots to ensure proper rendering.
    """
    warnings.filterwarnings('default')
    plt.switch_backend("Agg")
    plt.style.use("seaborn-v0_8")
    sns.set_palette("husl")
    plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "WenQuanYi Zen Hei", "PingFang SC", "Arial Unicode MS", "Hiragino Sans GB"]
    plt.rcParams["axes.unicode_minus"] = False


class AnalyzeService:
    """
    数据分析服务类，提供CDE原料药数据的导入、分析和可视化功能
    """
    
    def __init__(self):
        self.base_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '..', 'minimax')
        self.input_dir = os.path.join(self.base_dir, 'user_input_files')
        self.charts_dir = os.path.join(self.base_dir, 'charts')
        self.setup_directories()
    
    def setup_directories(self):
        """
        创建必要的目录结构
        """
        os.makedirs(self.input_dir, exist_ok=True)
        os.makedirs(self.charts_dir, exist_ok=True)
    
    def analyze_excel_data(self, file_path: str) -> Dict[str, Any]:
        """
        分析Excel数据文件
        
        Args:
            file_path: Excel文件路径
        
        Returns:
            Dict[str, Any]: 分析结果
        """
        # 读取Excel文件
        df = pd.read_excel(file_path, sheet_name=0)
        
        # 1. 基本统计
        total_records = len(df)
        unique_drugs = df['品种名称'].nunique()
        unique_companies = df['企业名称'].nunique()
        
        # 2. 审批结果分布
        approval_dist = df['与制剂共同审评审批结果'].value_counts()
        
        # 3. Top 20 品种名称
        top_drugs = df['品种名称'].value_counts().head(20)
        
        # 4. Top 20 企业
        top_companies = df['企业名称'].value_counts().head(20)
        
        # 5. 产品来源分布
        source_dist = df['产品来源'].value_counts()
        
        # 6. 地区分布（提取省份）
        def extract_province(address):
            if pd.isna(address):
                return "未知"
            # 提取省份或直辖市
            patterns = [
                r'^(北京|上海|天津|重庆)',
                r'^(.{2,3}?省)',
                r'^(.{2,3}?自治区)',
                r'^(内蒙古|广西|西藏|宁夏|新疆)',
            ]
            for pattern in patterns:
                match = re.search(pattern, str(address))
                if match:
                    return match.group(1)
            return "其他"
        
        df['省份'] = df['企业地址'].apply(extract_province)
        province_dist = df['省份'].value_counts().head(20)
        
        # 7. 时间趋势分析
        df['更新日期_parsed'] = pd.to_datetime(df['更新日期'], errors='coerce')
        df['年份'] = df['更新日期_parsed'].dt.year
        
        year_dist = df['年份'].value_counts().sort_index()
        
        # 构建分析结果
        analysis_results = {
            "total_records": int(total_records),
            "unique_drugs": int(unique_drugs),
            "unique_companies": int(unique_companies),
            "approval_distribution": approval_dist.to_dict(),
            "top_20_drugs": top_drugs.to_dict(),
            "top_20_companies": top_companies.to_dict(),
            "source_distribution": source_dist.to_dict(),
            "top_20_provinces": province_dist.to_dict(),
            "year_distribution": {str(k): int(v) for k, v in year_dist.items() if pd.notna(k)}
        }
        
        # 保存处理后的数据
        processed_data_path = os.path.join(self.base_dir, 'processed_data.csv')
        df.to_csv(processed_data_path, index=False, encoding='utf-8-sig')
        
        # 保存分析结果
        results_path = os.path.join(self.base_dir, 'analysis_results.json')
        with open(results_path, 'w', encoding='utf-8') as f:
            json.dump(analysis_results, f, ensure_ascii=False, indent=2)
        
        return analysis_results
    
    def generate_charts(self) -> Dict[str, str]:
        """
        生成可视化图表
        
        Returns:
            Dict[str, str]: 图表路径映射
        """
        # 设置matplotlib
        setup_matplotlib_for_plotting()
        
        # 读取处理后的数据
        processed_data_path = os.path.join(self.base_dir, 'processed_data.csv')
        df = pd.read_csv(processed_data_path)
        
        results_path = os.path.join(self.base_dir, 'analysis_results.json')
        with open(results_path, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        charts = {}
        
        # 1. 审批结果分布饼图
        fig, ax = plt.subplots(figsize=(10, 8))
        approval_data = results['approval_distribution']
        colors = ['#66c2a5', '#fc8d62']
        explode = (0.05, 0)
        wedges, texts, autotexts = ax.pie(approval_data.values(),
                                            labels=approval_data.keys(),
                                            autopct='%1.1f%%',
                                            startangle=90,
                                            colors=colors,
                                            explode=explode,
                                            textprops={'fontsize': 14})
        ax.set_title('审批结果分布', fontsize=18, fontweight='bold', pad=20)
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(12)
        plt.tight_layout()
        approval_path = os.path.join(self.charts_dir, 'approval_distribution.png')
        plt.savefig(approval_path, dpi=300, bbox_inches='tight')
        plt.close()
        charts['approval_distribution'] = approval_path
        
        # 2. Top 15 品种名称条形图
        fig, ax = plt.subplots(figsize=(12, 8))
        top_drugs = dict(list(results['top_20_drugs'].items())[:15])
        bars = ax.barh(list(top_drugs.keys())[::-1], list(top_drugs.values())[::-1],
                       color='#8da0cb', edgecolor='black', linewidth=0.5)
        ax.set_xlabel('登记数量', fontsize=14, fontweight='bold')
        ax.set_title('Top 15 原料药品种', fontsize=18, fontweight='bold', pad=20)
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        # 添加数值标签
        for bar in bars:
            width = bar.get_width()
            ax.text(width + 1, bar.get_y() + bar.get_height()/2,
                    f'{int(width)}', ha='left', va='center', fontsize=10)
        plt.tight_layout()
        drugs_path = os.path.join(self.charts_dir, 'top_drugs.png')
        plt.savefig(drugs_path, dpi=300, bbox_inches='tight')
        plt.close()
        charts['top_drugs'] = drugs_path
        
        # 3. Top 15 企业条形图
        fig, ax = plt.subplots(figsize=(12, 10))
        top_companies = dict(list(results['top_20_companies'].items())[:15])
        bars = ax.barh(list(top_companies.keys())[::-1], list(top_companies.values())[::-1],
                       color='#e78ac3', edgecolor='black', linewidth=0.5)
        ax.set_xlabel('登记数量', fontsize=14, fontweight='bold')
        ax.set_title('Top 15 原料药企业', fontsize=18, fontweight='bold', pad=20)
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        for bar in bars:
            width = bar.get_width()
            ax.text(width + 2, bar.get_y() + bar.get_height()/2,
                    f'{int(width)}', ha='left', va='center', fontsize=10)
        plt.tight_layout()
        companies_path = os.path.join(self.charts_dir, 'top_companies.png')
        plt.savefig(companies_path, dpi=300, bbox_inches='tight')
        plt.close()
        charts['top_companies'] = companies_path
        
        # 4. 产品来源分布饼图
        fig, ax = plt.subplots(figsize=(10, 8))
        source_data = results['source_distribution']
        colors_source = sns.color_palette("Set3", len(source_data))
        wedges, texts, autotexts = ax.pie(source_data.values(),
                                            labels=source_data.keys(),
                                            autopct='%1.1f%%',
                                            startangle=45,
                                            colors=colors_source,
                                            textprops={'fontsize': 11})
        ax.set_title('产品来源分布', fontsize=18, fontweight='bold', pad=20)
        for autotext in autotexts:
            autotext.set_color('black')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(10)
        plt.tight_layout()
        source_path = os.path.join(self.charts_dir, 'source_distribution.png')
        plt.savefig(source_path, dpi=300, bbox_inches='tight')
        plt.close()
        charts['source_distribution'] = source_path
        
        # 5. Top 10 省份条形图
        fig, ax = plt.subplots(figsize=(12, 8))
        provinces = results['top_20_provinces']
        # 排除"其他"
        provinces_filtered = {k: v for k, v in provinces.items() if k != '其他'}
        top_10_provinces = dict(list(provinces_filtered.items())[:10])
        bars = ax.barh(list(top_10_provinces.keys())[::-1], list(top_10_provinces.values())[::-1],
                       color='#a6d854', edgecolor='black', linewidth=0.5)
        ax.set_xlabel('登记数量', fontsize=14, fontweight='bold')
        ax.set_title('Top 10 省份/地区分布', fontsize=18, fontweight='bold', pad=20)
        ax.grid(axis='x', alpha=0.3, linestyle='--')
        for bar in bars:
            width = bar.get_width()
            ax.text(width + 10, bar.get_y() + bar.get_height()/2,
                    f'{int(width)}', ha='left', va='center', fontsize=10)
        plt.tight_layout()
        provinces_path = os.path.join(self.charts_dir, 'top_provinces.png')
        plt.savefig(provinces_path, dpi=300, bbox_inches='tight')
        plt.close()
        charts['top_provinces'] = provinces_path
        
        # 6. 年度趋势折线图
        fig, ax = plt.subplots(figsize=(14, 8))
        year_data = {int(float(k)): v for k, v in results['year_distribution'].items()}
        years = sorted(year_data.keys())
        values = [year_data[y] for y in years]
        ax.plot(years, values, marker='o', linewidth=3, markersize=10,
                color='#ff7f00', markerfacecolor='#ff7f00', markeredgecolor='black', markeredgewidth=1.5)
        ax.fill_between(years, values, alpha=0.3, color='#ff7f00')
        ax.set_xlabel('年份', fontsize=14, fontweight='bold')
        ax.set_ylabel('登记数量', fontsize=14, fontweight='bold')
        ax.set_title('年度登记趋势', fontsize=18, fontweight='bold', pad=20)
        ax.grid(True, alpha=0.3, linestyle='--')
        # 添加数值标签
        for year, value in zip(years, values):
            ax.text(year, value + 100, f'{value:,}', ha='center', va='bottom', fontsize=10, fontweight='bold')
        plt.tight_layout()
        trend_path = os.path.join(self.charts_dir, 'year_trend.png')
        plt.savefig(trend_path, dpi=300, bbox_inches='tight')
        plt.close()
        charts['year_trend'] = trend_path
        
        # 7. 综合概览仪表盘
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # 统计数字卡片
        ax1 = fig.add_subplot(gs[0, 0])
        ax1.axis('off')
        ax1.text(0.5, 0.7, '总记录数', ha='center', va='center', fontsize=16, fontweight='bold')
        ax1.text(0.5, 0.3, f"{results['total_records']:,}", ha='center', va='center', fontsize=32, fontweight='bold', color='#e41a1c')
        ax1.add_patch(plt.Rectangle((0.05, 0.05), 0.9, 0.9, fill=False, edgecolor='#e41a1c', linewidth=3))
        
        ax2 = fig.add_subplot(gs[0, 1])
        ax2.axis('off')
        ax2.text(0.5, 0.7, '唯一品种数', ha='center', va='center', fontsize=16, fontweight='bold')
        ax2.text(0.5, 0.3, f"{results['unique_drugs']:,}", ha='center', va='center', fontsize=32, fontweight='bold', color='#377eb8')
        ax2.add_patch(plt.Rectangle((0.05, 0.05), 0.9, 0.9, fill=False, edgecolor='#377eb8', linewidth=3))
        
        ax3 = fig.add_subplot(gs[0, 2])
        ax3.axis('off')
        ax3.text(0.5, 0.7, '唯一企业数', ha='center', va='center', fontsize=16, fontweight='bold')
        ax3.text(0.5, 0.3, f"{results['unique_companies']:,}", ha='center', va='center', fontsize=32, fontweight='bold', color='#4daf4a')
        ax3.add_patch(plt.Rectangle((0.05, 0.05), 0.9, 0.9, fill=False, edgecolor='#4daf4a', linewidth=3))
        
        # 审批结果分布
        ax4 = fig.add_subplot(gs[1, 0])
        approval_data = results['approval_distribution']
        colors = ['#66c2a5', '#fc8d62']
        ax4.pie(approval_data.values(), labels=approval_data.keys(), autopct='%1.1f%%',
                startangle=90, colors=colors, textprops={'fontsize': 10})
        ax4.set_title('审批结果', fontsize=14, fontweight='bold')
        
        # Top 8品种
        ax5 = fig.add_subplot(gs[1, 1:])
        top_8_drugs = dict(list(results['top_20_drugs'].items())[:8])
        bars = ax5.barh(list(top_8_drugs.keys())[::-1], list(top_8_drugs.values())[::-1],
                       color='#8da0cb', edgecolor='black', linewidth=0.5)
        ax5.set_xlabel('数量', fontsize=11)
        ax5.set_title('Top 8 品种', fontsize=14, fontweight='bold')
        ax5.grid(axis='x', alpha=0.3, linestyle='--')
        for bar in bars:
            width = bar.get_width()
            ax5.text(width + 0.5, bar.get_y() + bar.get_height()/2, f'{int(width)}',
                    ha='left', va='center', fontsize=9)
        
        # 产品来源
        ax6 = fig.add_subplot(gs[2, 0])
        source_data = results['source_distribution']
        colors_source = sns.color_palette("Set3", len(source_data))
        ax6.pie(source_data.values(), labels=source_data.keys(), autopct='%1.1f%%',
                startangle=45, colors=colors_source, textprops={'fontsize': 8})
        ax6.set_title('产品来源', fontsize=14, fontweight='bold')
        
        # 年度趋势
        ax7 = fig.add_subplot(gs[2, 1:])
        year_data = {int(float(k)): v for k, v in results['year_distribution'].items()}
        years = sorted(year_data.keys())
        values = [year_data[y] for y in years]
        ax7.plot(years, values, marker='o', linewidth=2, markersize=6, color='#ff7f00')
        ax7.fill_between(years, values, alpha=0.3, color='#ff7f00')
        ax7.set_xlabel('年份', fontsize=11)
        ax7.set_ylabel('数量', fontsize=11)
        ax7.set_title('年度趋势', fontsize=14, fontweight='bold')
        ax7.grid(True, alpha=0.3, linestyle='--')
        
        fig.suptitle('CDE原料药数据综合仪表盘', fontsize=22, fontweight='bold', y=0.98)
        overview_path = os.path.join(self.charts_dir, 'dashboard_overview.png')
        plt.savefig(overview_path, dpi=300, bbox_inches='tight')
        plt.close()
        charts['dashboard_overview'] = overview_path
        
        return charts
    
    def get_analysis_results(self) -> Optional[Dict[str, Any]]:
        """
        获取分析结果
        
        Returns:
            Optional[Dict[str, Any]]: 分析结果
        """
        results_path = os.path.join(self.base_dir, 'analysis_results.json')
        if os.path.exists(results_path):
            with open(results_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def image_to_base64(self, image_path: str) -> str:
        """
        将图片转换为base64编码
        
        Args:
            image_path: 图片路径
        
        Returns:
            str: base64编码的图片
        """
        with open(image_path, 'rb') as f:
            return base64.b64encode(f.read()).decode()
    
    def get_chart_base64(self, chart_name: str) -> Optional[str]:
        """
        获取图表的base64编码
        
        Args:
            chart_name: 图表名称
        
        Returns:
            Optional[str]: base64编码的图表
        """
        chart_path = os.path.join(self.charts_dir, f'{chart_name}.png')
        if os.path.exists(chart_path):
            return self.image_to_base64(chart_path)
        return None
    
    def generate_dashboard_html(self) -> str:
        """
        生成HTML仪表盘
        
        Returns:
            str: HTML内容
        """
        results = self.get_analysis_results()
        if not results:
            return "<h1>暂无分析结果</h1>"
        
        # 生成HTML
        html_content = f"""
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>CDE原料药数据分析仪表盘</title>
            <style>
                * {{
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }}

                body {{
                    font-family: 'Segoe UI', 'Microsoft YaHei', Arial, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 20px;
                    min-height: 100vh;
                }}

                .container {{
                    max-width: 1400px;
                    margin: 0 auto;
                    background: white;
                    border-radius: 20px;
                    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                    overflow: hidden;
                }}

                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 40px;
                    text-align: center;
                }}

                .header h1 {{
                    font-size: 2.5em;
                    margin-bottom: 10px;
                    font-weight: 700;
                }}

                .header p {{
                    font-size: 1.1em;
                    opacity: 0.9;
                }}

                .stats-container {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                    gap: 20px;
                    padding: 40px;
                    background: #f8f9fa;
                }}

                .stat-card {{
                    background: white;
                    padding: 30px;
                    border-radius: 15px;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                    transition: transform 0.3s ease, box-shadow 0.3s ease;
                    border-left: 5px solid;
                }}

                .stat-card:hover {{
                    transform: translateY(-5px);
                    box-shadow: 0 8px 15px rgba(0, 0, 0, 0.2);
                }}

                .stat-card.red {{
                    border-left-color: #e41a1c;
                }}

                .stat-card.blue {{
                    border-left-color: #377eb8;
                }}

                .stat-card.green {{
                    border-left-color: #4daf4a;
                }}

                .stat-card.orange {{
                    border-left-color: #ff7f00;
                }}

                .stat-card h3 {{
                    font-size: 1.1em;
                    color: #666;
                    margin-bottom: 15px;
                }}

                .stat-card .value {{
                    font-size: 2.5em;
                    font-weight: 700;
                    color: #333;
                }}

                .content {{
                    padding: 40px;
                }}

                .section {{
                    margin-bottom: 50px;
                }}

                .section-title {{
                    font-size: 1.8em;
                    color: #333;
                    margin-bottom: 25px;
                    padding-bottom: 15px;
                    border-bottom: 3px solid #667eea;
                    font-weight: 600;
                }}

                .chart-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
                    gap: 30px;
                    margin-bottom: 30px;
                }}

                .chart-container {{
                    background: white;
                    padding: 20px;
                    border-radius: 15px;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                }}

                .chart-container img {{
                    width: 100%;
                    height: auto;
                    border-radius: 10px;
                }}

                .chart-title {{
                    font-size: 1.3em;
                    color: #333;
                    margin-bottom: 15px;
                    font-weight: 600;
                }}

                .full-width {{
                    grid-column: 1 / -1;
                }}

                .data-table {{
                    width: 100%;
                    border-collapse: collapse;
                    background: white;
                    border-radius: 10px;
                    overflow: hidden;
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                }}

                .data-table th {{
                    background: #667eea;
                    color: white;
                    padding: 15px;
                    text-align: left;
                    font-weight: 600;
                }}

                .data-table td {{
                    padding: 12px 15px;
                    border-bottom: 1px solid #eee;
                }}

                .data-table tr:hover {{
                    background: #f8f9fa;
                }}

                .footer {{
                    background: #2c3e50;
                    color: white;
                    text-align: center;
                    padding: 20px;
                    font-size: 0.9em;
                }}

                @media (max-width: 768px) {{
                    .chart-grid {{
                        grid-template-columns: 1fr;
                    }}

                    .stats-container {{
                        grid-template-columns: 1fr;
                    }}
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🏥 CDE原料药数据分析仪表盘</h1>
                    <p>数据来源：CDE原料药登记平台 | 更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>

                <div class="stats-container">
                    <div class="stat-card red">
                        <h3>总记录数</h3>
                        <div class="value">{results['total_records']:,}</div>
                    </div>
                    <div class="stat-card blue">
                        <h3>唯一品种数</h3>
                        <div class="value">{results['unique_drugs']:,}</div>
                    </div>
                    <div class="stat-card green">
                        <h3>唯一企业数</h3>
                        <div class="value">{results['unique_companies']:,}</div>
                    </div>
                    <div class="stat-card orange">
                        <h3>审批A类占比</h3>
                        <div class="value">{results['approval_distribution']['A'] / results['total_records'] * 100:.1f}%</div>
                    </div>
                </div>

                <div class="content">
                    <!-- 综合概览 -->
                    <div class="section">
                        <h2 class="section-title">📊 综合概览</h2>
                        <div class="chart-container full-width">
                            <img src="data:image/png;base64,{self.get_chart_base64('dashboard_overview')}" alt="综合概览">
                        </div>
                    </div>

                    <!-- 审批与来源分析 -->
                    <div class="section">
                        <h2 class="section-title">🔍 审批与来源分析</h2>
                        <div class="chart-grid">
                            <div class="chart-container">
                                <div class="chart-title">审批结果分布</div>
                                <img src="data:image/png;base64,{self.get_chart_base64('approval_distribution')}" alt="审批结果分布">
                            </div>
                            <div class="chart-container">
                                <div class="chart-title">产品来源分布</div>
                                <img src="data:image/png;base64,{self.get_chart_base64('source_distribution')}" alt="产品来源分布">
                            </div>
                        </div>
                    </div>

                    <!-- 品种与企业分析 -->
                    <div class="section">
                        <h2 class="section-title">💊 品种与企业分析</h2>
                        <div class="chart-grid">
                            <div class="chart-container">
                                <div class="chart-title">Top 15 原料药品种</div>
                                <img src="data:image/png;base64,{self.get_chart_base64('top_drugs')}" alt="Top 15品种">
                            </div>
                            <div class="chart-container">
                                <div class="chart-title">Top 15 原料药企业</div>
                                <img src="data:image/png;base64,{self.get_chart_base64('top_companies')}" alt="Top 15企业">
                            </div>
                        </div>
                    </div>

                    <!-- 地区与趋势分析 -->
                    <div class="section">
                        <h2 class="section-title">🌏 地区与趋势分析</h2>
                        <div class="chart-grid">
                            <div class="chart-container">
                                <div class="chart-title">Top 10 省份/地区分布</div>
                                <img src="data:image/png;base64,{self.get_chart_base64('top_provinces')}" alt="省份分布">
                            </div>
                            <div class="chart-container">
                                <div class="chart-title">年度登记趋势</div>
                                <img src="data:image/png;base64,{self.get_chart_base64('year_trend')}" alt="年度趋势">
                            </div>
                        </div>
                    </div>

                    <!-- 详细数据表 -->
                    <div class="section">
                        <h2 class="section-title">📋 详细数据</h2>

                        <h3 style="margin: 20px 0 10px 0; color: #333;">Top 20 品种名称</h3>
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>排名</th>
                                    <th>品种名称</th>
                                    <th>登记数量</th>
                                </tr>
                            </thead>
                            <tbody>
            """
        
        # 添加Top 20品种数据
        for idx, (drug, count) in enumerate(list(results['top_20_drugs'].items())[:20], 1):
            html_content += f"""
                                <tr>
                                    <td>{idx}</td>
                                    <td>{drug}</td>
                                    <td><strong>{count}</strong></td>
                                </tr>
            """
        
        html_content += f"""
                            </tbody>
                        </table>

                        <h3 style="margin: 30px 0 10px 0; color: #333;">Top 20 企业</h3>
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>排名</th>
                                    <th>企业名称</th>
                                    <th>登记数量</th>
                                </tr>
                            </thead>
                            <tbody>
            """
        
        # 添加Top 20企业数据
        for idx, (company, count) in enumerate(list(results['top_20_companies'].items())[:20], 1):
            html_content += f"""
                                <tr>
                                    <td>{idx}</td>
                                    <td>{company}</td>
                                    <td><strong>{count}</strong></td>
                                </tr>
            """
        
        html_content += f"""
                            </tbody>
                        </table>
                    </div>
                </div>

                <div class="footer">
                    <p>CDE原料药数据分析仪表盘 | 由原料情报局生成</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_content
