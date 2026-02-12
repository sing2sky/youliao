import json
import base64
from pathlib import Path

# 读取分析结果
with open('analysis_results.json', 'r', encoding='utf-8') as f:
    results = json.load(f)

# 将图片转换为base64
def image_to_base64(image_path):
    with open(image_path, 'rb') as f:
        return base64.b64encode(f.read()).decode()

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
            <p>数据来源：CDE原料药登记平台 | 更新时间：2026-01-15</p>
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
                    <img src="data:image/png;base64,{image_to_base64('charts/dashboard_overview.png')}" alt="综合概览">
                </div>
            </div>

            <!-- 审批与来源分析 -->
            <div class="section">
                <h2 class="section-title">🔍 审批与来源分析</h2>
                <div class="chart-grid">
                    <div class="chart-container">
                        <div class="chart-title">审批结果分布</div>
                        <img src="data:image/png;base64,{image_to_base64('charts/approval_distribution.png')}" alt="审批结果分布">
                    </div>
                    <div class="chart-container">
                        <div class="chart-title">产品来源分布</div>
                        <img src="data:image/png;base64,{image_to_base64('charts/source_distribution.png')}" alt="产品来源分布">
                    </div>
                </div>
            </div>

            <!-- 品种与企业分析 -->
            <div class="section">
                <h2 class="section-title">💊 品种与企业分析</h2>
                <div class="chart-grid">
                    <div class="chart-container">
                        <div class="chart-title">Top 15 原料药品种</div>
                        <img src="data:image/png;base64,{image_to_base64('charts/top_drugs.png')}" alt="Top 15品种">
                    </div>
                    <div class="chart-container">
                        <div class="chart-title">Top 15 原料药企业</div>
                        <img src="data:image/png;base64,{image_to_base64('charts/top_companies.png')}" alt="Top 15企业">
                    </div>
                </div>
            </div>

            <!-- 地区与趋势分析 -->
            <div class="section">
                <h2 class="section-title">🌏 地区与趋势分析</h2>
                <div class="chart-grid">
                    <div class="chart-container">
                        <div class="chart-title">Top 10 省份/地区分布</div>
                        <img src="data:image/png;base64,{image_to_base64('charts/top_provinces.png')}" alt="省份分布">
                    </div>
                    <div class="chart-container">
                        <div class="chart-title">年度登记趋势</div>
                        <img src="data:image/png;base64,{image_to_base64('charts/year_trend.png')}" alt="年度趋势">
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

html_content += """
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

html_content += """
                    </tbody>
                </table>
            </div>
        </div>

        <div class="footer">
            <p>CDE原料药数据分析仪表盘 | 由 Matrix Agent 生成</p>
        </div>
    </div>
</body>
</html>
"""

# 保存HTML文件
with open('cde_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print("="*80)
print("HTML仪表盘生成完成！")
print("="*80)
print("文件路径: cde_dashboard.html")
print("请在浏览器中打开此文件查看交互式仪表盘")
print("="*80)
