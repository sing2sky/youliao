#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
原料产品信息展示Web API服务器
提供RESTful API接口，支持前端页面调用
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
from datetime import datetime
from api_supplier_dashboard import APISupplierDashboard
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 创建Flask应用
app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 初始化展示系统
dashboard = None

def init_dashboard():
    """初始化展示系统"""
    global dashboard
    try:
        # 使用真实的CDE数据库路径
        dashboard = APISupplierDashboard(sql_db_path="d:\\youliaotest\\data\\youliao_main.db")
        logger.info("原料产品信息展示系统初始化成功")
        return True
    except Exception as e:
        logger.error(f"初始化展示系统失败: {e}")
        return False

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'system': 'API Supplier Dashboard Server'
    })

@app.route('/api/search', methods=['GET'])
def search_api():
    """
    搜索原料品种接口
    
    Query Parameters:
        q: 搜索关键词（原料品种名称）
        limit: 返回结果数量限制（默认10）
    """
    try:
        search_query = request.args.get('q', '').strip()
        limit = int(request.args.get('limit', 10))
        
        if not search_query:
            return jsonify({
                'success': False,
                'error': '搜索关键词不能为空',
                'timestamp': datetime.now().isoformat()
            }), 400
        
        # 获取综合仪表板数据
        dashboard_data = dashboard.get_comprehensive_api_dashboard(search_query)
        
        # 格式化响应数据
        response_data = {
            'success': True,
            'query': search_query,
            'timestamp': datetime.now().isoformat(),
            'data': dashboard_data
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"搜索接口错误: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/basic_info/<api_name>', methods=['GET'])
def get_basic_info(api_name):
    """
    获取原料品种基本信息接口
    
    Path Parameters:
        api_name: 原料品种名称
    """
    try:
        basic_info = dashboard.get_api_basic_info(api_name)
        
        response_data = {
            'success': True,
            'api_name': api_name,
            'timestamp': datetime.now().isoformat(),
            'data': basic_info
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"获取基本信息错误: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/activity_analysis/<api_name>', methods=['GET'])
def get_activity_analysis(api_name):
    """
    获取企业活跃度分析接口
    
    Path Parameters:
        api_name: 原料品种名称
    """
    try:
        activity_analysis = dashboard.calculate_supplier_activity(api_name)
        
        response_data = {
            'success': True,
            'api_name': api_name,
            'timestamp': datetime.now().isoformat(),
            'data': activity_analysis
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"获取活跃度分析错误: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/supply_chain/<api_name>', methods=['GET'])
def get_supply_chain(api_name):
    """
    获取供应链网络接口
    
    Path Parameters:
        api_name: 原料品种名称
    """
    try:
        supply_chain = dashboard.get_api_supply_chain_network(api_name)
        
        response_data = {
            'success': True,
            'api_name': api_name,
            'timestamp': datetime.now().isoformat(),
            'data': supply_chain
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"获取供应链网络错误: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/suggestions', methods=['GET'])
def get_suggestions():
    """
    获取热门原料品种建议接口
    
    Query Parameters:
        limit: 返回建议数量（默认20）
    """
    try:
        limit = int(request.args.get('limit', 20))
        
        # 热门原料品种建议（实际应用中应从数据库获取）
        popular_apis = [
            '盐酸曲马多', '青霉素', '维生素C', '胰岛素', '头孢曲松钠',
            '阿莫西林', '布洛芬', '对乙酰氨基酚', '奥美拉唑', '阿司匹林',
            '氯雷他定', '二甲双胍', '氨氯地平', '辛伐他汀', '缬沙坦',
            '左氧氟沙星', '阿奇霉素', '克林霉素', '氟康唑', '利巴韦林'
        ]
        
        suggestions = popular_apis[:limit]
        
        response_data = {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'data': {
                'suggestions': suggestions,
                'total': len(suggestions)
            }
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"获取建议错误: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """获取系统统计信息接口"""
    try:
        # 模拟统计信息（实际应用中应从数据库计算）
        statistics = {
            'total_apis': 1500,
            'total_companies': 850,
            'total_filings': 37137,
            'recent_activity': {
                'last_7_days': 45,
                'last_30_days': 210,
                'last_90_days': 580
            },
            'market_coverage': {
                'antibiotics': 28.5,
                'cardiovascular': 15.2,
                'endocrine': 12.8,
                'nervous_system': 18.3,
                'others': 25.2
            }
        }
        
        response_data = {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'data': statistics
        }
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"获取统计信息错误: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

# 错误处理
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': '接口不存在',
        'timestamp': datetime.now().isoformat()
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': '服务器内部错误',
        'timestamp': datetime.now().isoformat()
    }), 500

if __name__ == '__main__':
    # 初始化系统
    if init_dashboard():
        # 启动Web服务器
        logger.info("启动原料产品信息展示Web API服务器...")
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True,
            threaded=True
        )
    else:
        logger.error("系统初始化失败，无法启动服务器")

# 前端页面调用示例HTML
frontend_example = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>原料产品信息展示系统</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        .search-box { margin-bottom: 20px; }
        .search-input { width: 300px; padding: 10px; font-size: 16px; }
        .search-btn { padding: 10px 20px; font-size: 16px; background: #1890ff; color: white; border: none; cursor: pointer; }
        .result-section { margin-top: 30px; }
        .section-title { font-size: 18px; font-weight: bold; margin-bottom: 10px; }
        .company-card { border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 5px; }
        .label { display: inline-block; padding: 2px 8px; margin: 2px; border-radius: 3px; font-size: 12px; color: white; }
        .high-activity { background: #52c41a; }
        .medium-activity { background: #faad14; }
        .low-activity { background: #ff4d4f; }
        .new-supplier { background: #1890ff; }
        .dominant-supplier { background: #722ed1; }
    </style>
</head>
<body>
    <div class="container">
        <h1>原料产品信息展示系统</h1>
        
        <div class="search-box">
            <input type="text" class="search-input" id="searchInput" placeholder="输入原料品种名称...">
            <button class="search-btn" onclick="searchAPI()">搜索</button>
        </div>
        
        <div id="results"></div>
    </div>

    <script>
        async function searchAPI() {
            const query = document.getElementById('searchInput').value.trim();
            if (!query) {
                alert('请输入搜索关键词');
                return;
            }

            try {
                const response = await fetch(`http://localhost:5000/api/search?q=${encodeURIComponent(query)}`);
                const data = await response.json();

                if (data.success) {
                    displayResults(data.data);
                } else {
                    document.getElementById('results').innerHTML = `<p style="color: red;">错误: ${data.error}</p>`;
                }
            } catch (error) {
                document.getElementById('results').innerHTML = `<p style="color: red;">请求失败: ${error.message}</p>`;
            }
        }

        function displayResults(data) {
            let html = '';

            // 基本信息
            if (data.basic_info && data.basic_info.basic_info) {
                html += `<div class="result-section">
                    <div class="section-title">基本信息</div>
                    <p>注册记录: ${data.basic_info.statistics.total_registrations} 条</p>
                    <p>涉及企业: ${data.basic_info.statistics.total_companies} 家</p>
                    <p>最新更新: ${data.basic_info.statistics.latest_update}</p>
                </div>`;
            }

            // 活跃度分析
            if (data.activity_analysis && data.activity_analysis.activity_analysis) {
                const analysis = data.activity_analysis.activity_analysis;
                html += `<div class="result-section">
                    <div class="section-title">企业活跃度分析</div>
                    <p>总备案: ${analysis.total_filings} 条，涉及 ${analysis.total_companies} 家企业</p>
                    <p>市场集中度: CR4=${analysis.market_concentration.cr4}, HHI=${analysis.market_concentration.hhi}</p>
                    <div class="section-title">企业标签</div>`;

                if (analysis.labeled_companies) {
                    Object.entries(analysis.labeled_companies).forEach(([company, stats]) => {
                        html += `<div class="company-card">
                            <strong>${company}</strong>
                            <p>活跃度: ${stats.activity_score} | 备案数量: ${stats.filing_count} | 市场份额: ${(stats.market_share * 100).toFixed(1)}%</p>
                            <div>`;
                        
                        stats.labels.forEach(label => {
                            html += `<span class="label ${label.label.replace('供应商', '').toLowerCase().replace(' ', '-')}">${label.label}</span>`;
                        });
                        
                        html += `</div></div>`;
                    });
                }
                
                html += '</div>';
            }

            // 供应链网络
            if (data.supply_chain_network && data.supply_chain_network.network_data) {
                const network = data.supply_chain_network.network_data;
                html += `<div class="result-section">
                    <div class="section-title">供应链网络</div>
                    <p>网络规模: ${network.statistics.total_nodes} 个节点, ${network.statistics.total_links} 条关系</p>
                    <p>制剂企业: ${network.statistics.manufacturer_count} 家，供应商: ${network.statistics.supplier_count} 家</p>
                </div>`;
            }

            document.getElementById('results').innerHTML = html;
        }
    </script>
</body>
</html>
'''

# 保存前端示例到文件
with open('frontend_example.html', 'w', encoding='utf-8') as f:
    f.write(frontend_example)

logger.info("前端示例页面已保存到 frontend_example.html")