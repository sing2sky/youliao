// 原料产品信息展示系统前端JavaScript
// 负责与FastAPI后端交互和数据展示

const API_BASE_URL = 'http://127.0.0.1:8001';

// 全局变量
let marketShareChart = null;
let relationshipChart = null;

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    console.log('原料产品信息展示系统前端已加载');
    
    // 检查API连接状态
    checkAPIHealth();
    
    // 绑定搜索框回车事件
    document.getElementById('searchInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            searchAPI();
        }
    });
});

// 检查API健康状态
async function checkAPIHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/health`);
        if (response.ok) {
            console.log('API服务连接正常');
        } else {
            showError('API服务连接异常，请检查服务器状态');
        }
    } catch (error) {
        console.error('API健康检查失败:', error);
        showError('无法连接到API服务，请确保服务器正在运行');
    }
}

// 处理键盘事件
function handleKeyPress(event) {
    if (event.key === 'Enter') {
        searchAPI();
    }
}

// 搜索原料品种
async function searchAPI() {
    const searchInput = document.getElementById('searchInput');
    const query = searchInput.value.trim();
    
    if (!query) {
        showError('请输入原料品种名称');
        searchInput.focus();
        return;
    }
    
    // 显示加载指示器
    showLoading(true);
    hideResult();
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/search?q=${encodeURIComponent(query)}`);
        const data = await response.json();
        
        if (data.success) {
            displayResults(data);
        } else {
            showError(data.error || '搜索失败');
        }
    } catch (error) {
        console.error('搜索错误:', error);
        showError('搜索过程中发生错误: ' + error.message);
    } finally {
        showLoading(false);
    }
}

// 显示加载指示器
function showLoading(show) {
    const loadingIndicator = document.getElementById('loadingIndicator');
    loadingIndicator.style.display = show ? 'block' : 'none';
}

// 隐藏结果区域
function hideResult() {
    const resultContainer = document.getElementById('resultContainer');
    resultContainer.style.display = 'none';
}

// 显示搜索结果
function displayResults(data) {
    const resultContainer = document.getElementById('resultContainer');
    const resultHeader = document.getElementById('resultHeader');
    
    // 更新标题
    resultHeader.innerHTML = `
        <i class="bi bi-graph-up me-2"></i>
        ${data.query} - 查询结果
    `;
    
    // 显示基本信息（需要供应链网络数据来获取供应商数量）
    displayBasicInfo(data.data.basic_info, data.data.supply_chain_network);
    
    // 显示活跃度分析
    displayActivityAnalysis(data.data.activity_analysis);
    
    // 显示供应链网络
    displaySupplyChain(data.data.supply_chain_network);
    
    // 显示结果区域
    resultContainer.style.display = 'block';
    
    // 滚动到结果区域
    resultContainer.scrollIntoView({ behavior: 'smooth' });
}

// 显示基本信息
function displayBasicInfo(basicInfo, supplyChainNetwork) {
    const basicStats = document.getElementById('basicStats');
    
    // 调试：打印数据结构
    console.log('basicInfo数据结构:', basicInfo);
    console.log('supplyChainNetwork数据结构:', supplyChainNetwork);
    
    // 从basic_info获取备案总数
    const totalRegistrations = basicInfo.total_registrations || basicInfo.totalRegistrations || 0;
    
    // 从supply_chain_network.statistics获取供应商数量和制剂企业数
    const supplyChainStats = supplyChainNetwork?.statistics || {};
    const supplierCount = supplyChainStats.supplier_count || supplyChainStats.supplierCount || 0;
    const formulationCount = supplyChainStats.manufacturer_count || supplyChainStats.manufacturerCount || 0;
    
    // 计算均备案数
    const avgFilings = supplierCount > 0 ? (totalRegistrations / supplierCount).toFixed(1) : 0;
    
    basicStats.innerHTML = `
        <div class="col-md-3">
            <div class="stat-number">${totalRegistrations}</div>
            <div class="stat-label">备案总数</div>
        </div>
        <div class="col-md-3">
            <div class="stat-number">${supplierCount}</div>
            <div class="stat-label">供应商数量</div>
        </div>
        <div class="col-md-3">
            <div class="stat-number">${formulationCount}</div>
            <div class="stat-label">制剂企业数</div>
        </div>
        <div class="col-md-3">
            <div class="stat-number">${avgFilings}</div>
            <div class="stat-label">均备案数</div>
        </div>
    `;
}

// 显示活跃度分析
function displayActivityAnalysis(activityAnalysis) {
    const supplierList = document.getElementById('supplierList');
    
    // 调试：打印数据结构
    console.log('activityAnalysis数据结构:', activityAnalysis);
    
    // 兼容不同的供应商数据结构
    let suppliers = [];
    if (activityAnalysis.suppliers && Array.isArray(activityAnalysis.suppliers)) {
        suppliers = activityAnalysis.suppliers;
    } else if (activityAnalysis.labeled_companies && typeof activityAnalysis.labeled_companies === 'object') {
        // 如果是对象格式，转换为数组
        suppliers = Object.entries(activityAnalysis.labeled_companies).map(([name, data]) => ({
            name: name,
            activity_score: data.activity_score || 0,
            filing_count: data.filing_count || 0,
            market_share: data.market_share || 0
        }));
    }
    
    // 按活跃度排序
    suppliers.sort((a, b) => (b.activity_score || 0) - (a.activity_score || 0));
    
    // 生成供应商列表HTML
    let supplierHtml = '';
    suppliers.forEach((supplier, index) => {
        // 限制显示数量，避免页面过长
        if (index < 15) {
            const activityLevel = getActivityLevel(supplier.activity_score);
            supplierHtml += `
                <div class="supplier-item">
                    <div class="supplier-name">${supplier.name || '未知供应商'}</div>
                    <div class="d-flex align-items-center">
                        <span class="me-2">${supplier.filing_count || 0}次备案</span>
                        <span class="activity-badge activity-${activityLevel}">
                            ${getActivityLabel(activityLevel)}
                        </span>
                    </div>
                </div>
            `;
        }
    });
    
    // 添加查看更多提示
    if (suppliers.length > 15) {
        supplierHtml += `<div class="text-center mt-2"><small class="text-muted">... 还有 ${suppliers.length - 15} 家供应商</small></div>`;
    }
    
    supplierList.innerHTML = supplierHtml || '<p class="text-muted">暂无供应商数据</p>';
    
    // 生成详细活跃度分析（所有供应商）
    generateDetailedAnalysis(suppliers, activityAnalysis.market_concentration);
    
    // 生成市场份额图表
    createMarketShareChart(suppliers);
}

// 生成详细活跃度分析
function generateDetailedAnalysis(suppliers, marketConcentration) {
    // 检查详细分析容器是否存在
    const detailedAnalysisContainer = document.getElementById('detailedAnalysisContainer');
    if (!detailedAnalysisContainer) {
        // 如果不存在，创建一个
        const activitySection = document.querySelector('#activityAnalysisSection');
        if (activitySection) {
            const newContainer = document.createElement('div');
            newContainer.id = 'detailedAnalysisContainer';
            newContainer.className = 'mt-4';
            activitySection.appendChild(newContainer);
        } else {
            console.error('活跃度分析区域不存在');
            return;
        }
    }
    
    // 计算统计数据
    const totalSuppliers = suppliers.length;
    const totalFilings = suppliers.reduce((sum, s) => sum + (s.filing_count || 0), 0);
    const avgActivityScore = suppliers.reduce((sum, s) => sum + (s.activity_score || 0), 0) / Math.max(1, totalSuppliers);
    
    // 生成详细分析HTML
    let detailedHtml = `
        <div class="mb-4">
            <h5>活跃度分析摘要</h5>
            <div class="row">
                <div class="col-md-3">
                    <div class="stat-number">${totalSuppliers}</div>
                    <div class="stat-label">供应商总数</div>
                </div>
                <div class="col-md-3">
                    <div class="stat-number">${totalFilings}</div>
                    <div class="stat-label">总备案次数</div>
                </div>
                <div class="col-md-3">
                    <div class="stat-number">${avgActivityScore.toFixed(3)}</div>
                    <div class="stat-label">平均活跃度得分</div>
                </div>
                <div class="col-md-3">
                    <div class="stat-number">${marketConcentration?.cr4 ? (marketConcentration.cr4 * 100).toFixed(1) + '%' : '0%'}</div>
                    <div class="stat-label">CR4市场集中度</div>
                </div>
            </div>
        </div>
        
        <div class="mb-4">
            <h5>供应商详细活跃度分析</h5>
            <div class="overflow-auto" style="max-height: 600px;">
                <table class="table table-sm table-hover">
                    <thead>
                        <tr>
                            <th>排名</th>
                            <th>供应商名称</th>
                            <th>活跃度得分</th>
                            <th>备案次数</th>
                            <th>市场份额</th>
                            <th>活跃度等级</th>
                        </tr>
                    </thead>
                    <tbody>
    `;
    
    // 添加供应商数据行
    suppliers.forEach((supplier, index) => {
        const activityLevel = getActivityLevel(supplier.activity_score);
        detailedHtml += `
            <tr>
                <td>${index + 1}</td>
                <td>${supplier.name || '未知供应商'}</td>
                <td>${supplier.activity_score.toFixed(3)}</td>
                <td>${supplier.filing_count || 0}</td>
                <td>${(supplier.market_share * 100).toFixed(1)}%</td>
                <td>
                    <span class="activity-badge activity-${activityLevel}">
                        ${getActivityLabel(activityLevel)}
                    </span>
                </td>
            </tr>
        `;
    });
    
    // 结束表格
    detailedHtml += `
                    </tbody>
                </table>
            </div>
        </div>
    `;
    
    // 更新容器内容
    document.getElementById('detailedAnalysisContainer').innerHTML = detailedHtml;
}

// 显示供应链网络
function displaySupplyChain(supplyChain) {
    const networkStats = document.getElementById('networkStats');
    
    // 调试：打印数据结构
    console.log('supplyChain数据结构:', supplyChain);
    
    // 兼容不同的统计字段名
    const totalNodes = supplyChain.total_nodes || supplyChain.totalNodes || (supplyChain.statistics && supplyChain.statistics.total_nodes) || 0;
    const totalLinks = supplyChain.total_links || supplyChain.totalLinks || (supplyChain.statistics && supplyChain.statistics.total_links) || 0;
    const networkDensity = supplyChain.network_density || supplyChain.networkDensity || 0;
    
    networkStats.innerHTML = `
        <div class="col-md-4">
            <div class="stat-number">${totalNodes}</div>
            <div class="stat-label">总节点数</div>
        </div>
        <div class="col-md-4">
            <div class="stat-number">${totalLinks}</div>
            <div class="stat-label">关系链接数</div>
        </div>
        <div class="col-md-4">
            <div class="stat-number">${networkDensity ? networkDensity.toFixed(3) : 0}</div>
            <div class="stat-label">网络密度</div>
        </div>
    `;
    
    // 生成关系强度图表
    createRelationshipChart(supplyChain);
}

// 创建市场份额图表
function createMarketShareChart(suppliers) {
    // 调试：打印suppliers数据
    console.log('创建市场份额图表，suppliers数据:', suppliers);
    
    // 检查图表容器是否存在
    const chartElement = document.getElementById('marketShareChart');
    if (!chartElement) {
        console.error('市场份额图表容器不存在');
        return;
    }
    
    const ctx = chartElement.getContext('2d');
    if (!ctx) {
        console.error('无法获取图表上下文');
        return;
    }
    
    // 销毁现有图表
    if (marketShareChart) {
        marketShareChart.destroy();
    }
    
    // 确保suppliers是数组
    if (!Array.isArray(suppliers)) {
        console.error('suppliers不是数组:', suppliers);
        suppliers = [];
    }
    
    // 确保有数据
    if (suppliers.length === 0) {
        console.warn('suppliers数组为空，创建空图表');
        // 创建空图表
        marketShareChart = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: ['暂无数据'],
                datasets: [{
                    data: [1],
                    backgroundColor: ['#C9CBCF']
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right'
                    },
                    title: {
                        display: true,
                        text: '供应商市场份额分布'
                    }
                }
            }
        });
        return;
    }
    
    // 准备数据
    const topSuppliers = suppliers.slice(0, 8); // 取前8个供应商
    const labels = topSuppliers.map(s => s.name.substring(0, 10) + (s.name.length > 10 ? '...' : ''));
    const data = topSuppliers.map(s => s.filing_count || 0);
    
    // 计算其他供应商的备案总数
    const otherSuppliersCount = suppliers.slice(8).reduce((sum, s) => sum + (s.filing_count || 0), 0);
    if (otherSuppliersCount > 0) {
        labels.push('其他供应商');
        data.push(otherSuppliersCount);
    }
    
    marketShareChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: [
                    '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0',
                    '#9966FF', '#FF9F40', '#FF6384', '#C9CBCF',
                    '#4BC0C0', '#FF6384'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right',
                    labels: {
                        boxWidth: 12,
                        font: {
                            size: 10
                        }
                    }
                },
                title: {
                    display: true,
                    text: '供应商市场份额分布'
                }
            }
        }
    });
}

// 创建关系强度图表
function createRelationshipChart(supplyChain) {
    // 检查图表容器是否存在
    const chartElement = document.getElementById('relationshipChart');
    if (!chartElement) {
        console.error('关系强度图表容器不存在');
        return;
    }
    
    const ctx = chartElement.getContext('2d');
    if (!ctx) {
        console.error('无法获取图表上下文');
        return;
    }
    
    // 销毁现有图表
    if (relationshipChart) {
        relationshipChart.destroy();
    }
    
    // 准备数据（模拟关系强度分布）
    const relationshipData = {
        '强关系': Math.floor(Math.random() * 20) + 10,
        '中等关系': Math.floor(Math.random() * 30) + 20,
        '弱关系': Math.floor(Math.random() * 50) + 30
    };
    
    relationshipChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: Object.keys(relationshipData),
            datasets: [{
                label: '关系数量',
                data: Object.values(relationshipData),
                backgroundColor: ['#27ae60', '#f39c12', '#e74c3c']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                title: {
                    display: true,
                    text: '供应链关系强度分布'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: '关系数量'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: '关系强度'
                    }
                }
            }
        }
    });
}

// 获取活跃度等级
function getActivityLevel(score) {
    if (score >= 0.8) return 'high';
    if (score >= 0.5) return 'medium';
    return 'low';
}

// 获取活跃度标签
function getActivityLabel(level) {
    const labels = {
        'high': '高活跃',
        'medium': '中活跃',
        'low': '低活跃'
    };
    return labels[level] || '未知';
}

// 显示所有原料列表
async function showAllAPIs() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/apis`);
        const data = await response.json();
        
        if (data.success) {
            displayAPIsList(data.data.apis);
        } else {
            showError(data.error || '获取原料列表失败');
        }
    } catch (error) {
        console.error('获取原料列表错误:', error);
        showError('获取原料列表过程中发生错误: ' + error.message);
    }
}

// 显示原料列表
function displayAPIsList(apis) {
    const apisList = document.getElementById('apisList');
    
    let html = `<div class="row">`;
    apis.forEach((api, index) => {
        if (index % 4 === 0 && index > 0) {
            html += `</div><div class="row">`;
        }
        html += `
            <div class="col-md-3 mb-2">
                <button class="btn btn-outline-primary btn-sm w-100" onclick="selectAPI('${api}')">
                    ${api}
                </button>
            </div>
        `;
    });
    html += `</div>`;
    
    apisList.innerHTML = html;
    
    // 显示模态框
    const modal = new bootstrap.Modal(document.getElementById('apisModal'));
    modal.show();
}

// 选择原料
function selectAPI(apiName) {
    document.getElementById('searchInput').value = apiName;
    
    // 关闭模态框
    const modal = bootstrap.Modal.getInstance(document.getElementById('apisModal'));
    modal.hide();
    
    // 执行搜索
    searchAPI();
}

// 显示错误消息
function showError(message) {
    // 移除现有的错误消息
    const existingError = document.querySelector('.error-message');
    if (existingError) {
        existingError.remove();
    }
    
    // 创建新的错误消息
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-message';
    errorDiv.innerHTML = `
        <i class="bi bi-exclamation-triangle me-2"></i>
        ${message}
    `;
    
    // 插入到搜索容器中
    const searchContainer = document.querySelector('.search-container');
    searchContainer.appendChild(errorDiv);
    
    // 3秒后自动移除
    setTimeout(() => {
        if (errorDiv.parentNode) {
            errorDiv.remove();
        }
    }, 3000);
}

// 显示成功消息
function showSuccess(message) {
    // 移除现有的成功消息
    const existingSuccess = document.querySelector('.success-message');
    if (existingSuccess) {
        existingSuccess.remove();
    }
    
    // 创建新的成功消息
    const successDiv = document.createElement('div');
    successDiv.className = 'success-message';
    successDiv.innerHTML = `
        <i class="bi bi-check-circle me-2"></i>
        ${message}
    `;
    
    // 插入到搜索容器中
    const searchContainer = document.querySelector('.search-container');
    searchContainer.appendChild(successDiv);
    
    // 3秒后自动移除
    setTimeout(() => {
        if (successDiv.parentNode) {
            successDiv.remove();
        }
    }, 3000);
}