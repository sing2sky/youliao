<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import axios from 'axios'
import * as echarts from 'echarts'
import SearchPanel from '../components/SearchPanel.vue'

// API基础URL
const API_BASE_URL = 'http://localhost:8000'

// 状态管理
const kpiData = ref({})
const loading = ref(false)
const error = ref(null)
const searchQuery = ref('')
const searchResults = ref(null)
const searchLoading = ref(false)
const searchError = ref(null)
const showSkeleton = ref(false)
const showVarietyPanel = ref(false)
const varietyIntelligence = ref(null)
const varietyLoading = ref(false)
const varietyError = ref(null)
const charts = ref({})

// 获取KPI数据
const fetchData = async () => {
  loading.value = true
  error.value = null
  
  try {
    const response = await axios.get(`${API_BASE_URL}/api/v1/dashboard/summary`)
    
    if (response.data.code === 200) {
      kpiData.value = response.data.data?.current_month?.data || {}
    } else {
      error.value = response.data.message || '获取数据失败'
    }
  } catch (err) {
    error.value = '获取数据失败，请稍后重试'
    console.error('获取数据失败:', err)
    kpiData.value = {}
  } finally {
    loading.value = false
  }
}

// 搜索穿透
const searchPenetration = async (query) => {
  if (!query.trim()) {
    searchResults.value = null
    return
  }
  
  searchLoading.value = true
  searchError.value = null
  showSkeleton.value = true
  
  try {
    const response = await axios.get(`${API_BASE_URL}/api/v1/dashboard/search_penetration`, {
      params: { query }
    })
    
    if (response.data.code === 200) {
      // 延迟显示结果，让骨架屏有足够时间展示
      setTimeout(() => {
        searchResults.value = response.data.data
        showSkeleton.value = false
      }, 800)
    } else {
      searchError.value = response.data.message || '搜索失败'
      showSkeleton.value = false
    }
  } catch (err) {
    searchError.value = '搜索失败，请稍后重试'
    console.error('搜索失败:', err)
    showSkeleton.value = false
  } finally {
    searchLoading.value = false
  }
}

// 获取品种深度分析数据
const fetchVarietyIntelligence = async (name) => {
  varietyLoading.value = true
  varietyError.value = null
  showSkeleton.value = true
  
  try {
    const response = await axios.get(`${API_BASE_URL}/api/v1/dashboard/variety_intelligence`, {
      params: { name }
    })
    
    if (response.data.code === 200) {
      // 延迟显示结果，让骨架屏有足够时间展示
      setTimeout(() => {
        varietyIntelligence.value = response.data.data
        showVarietyPanel.value = true
        showSkeleton.value = false
        initCharts()
      }, 800)
    } else {
      varietyError.value = response.data.message || '获取品种分析数据失败'
      showSkeleton.value = false
    }
  } catch (err) {
    varietyError.value = '获取品种分析数据失败，请稍后重试'
    console.error('获取品种分析数据失败:', err)
    showSkeleton.value = false
  } finally {
    varietyLoading.value = false
  }
}

// 处理搜索事件
const handleSearch = (query) => {
  searchQuery.value = query
  // 先尝试获取品种深度分析数据
  fetchVarietyIntelligence(query)
}

// 处理热门词点击
const handleHotwordClick = (hotword) => {
  searchQuery.value = hotword
}

// 处理厂家点击（二级穿透）
const handleCompanyClick = (companyName) => {
  // 隐藏品种面板，显示厂家的品种版图
  showVarietyPanel.value = false
  searchPenetration(companyName)
}

// 初始化图表
const initCharts = () => {
  if (!varietyIntelligence.value) return
  
  // 销毁现有图表
  Object.values(charts.value).forEach(chart => chart.resize())
  charts.value = {}
  
  // 初始化状态分布图表
  if (Object.keys(varietyIntelligence.value.status_distribution).length > 0) {
    const statusChart = echarts.init(document.getElementById('statusDistributionChart'))
    statusChart.setOption({
      title: {
        text: '状态分布',
        left: 'center'
      },
      tooltip: {
        trigger: 'item',
        formatter: '{a} <br/>{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        left: 'left',
        data: Object.keys(varietyIntelligence.value.status_distribution)
      },
      series: [
        {
          name: '状态',
          type: 'pie',
          radius: '50%',
          data: Object.entries(varietyIntelligence.value.status_distribution).map(([name, value]) => ({
            name,
            value
          })),
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }
      ]
    })
    charts.value.statusChart = statusChart
  }
  
  // 初始化来源分布图表
  if (Object.keys(varietyIntelligence.value.source_distribution).length > 0) {
    const sourceChart = echarts.init(document.getElementById('sourceDistributionChart'))
    sourceChart.setOption({
      title: {
        text: '来源分布',
        left: 'center'
      },
      tooltip: {
        trigger: 'item',
        formatter: '{a} <br/>{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        left: 'left',
        data: Object.keys(varietyIntelligence.value.source_distribution)
      },
      series: [
        {
          name: '来源',
          type: 'pie',
          radius: '50%',
          data: Object.entries(varietyIntelligence.value.source_distribution).map(([name, value]) => ({
            name,
            value
          })),
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }
      ]
    })
    charts.value.sourceChart = sourceChart
  }
  
  // 初始化时间分布图表
  if (Object.keys(varietyIntelligence.value.time_distribution).length > 0) {
    const timeChart = echarts.init(document.getElementById('timeDistributionChart'))
    timeChart.setOption({
      title: {
        text: '时间分布',
        left: 'center'
      },
      tooltip: {
        trigger: 'axis'
      },
      xAxis: {
        type: 'category',
        data: Object.keys(varietyIntelligence.value.time_distribution),
        axisLabel: {
          rotate: 45
        }
      },
      yAxis: {
        type: 'value'
      },
      series: [
        {
          data: Object.values(varietyIntelligence.value.time_distribution),
          type: 'bar',
          showBackground: true,
          backgroundStyle: {
            color: 'rgba(180, 180, 180, 0.2)'
          }
        }
      ]
    })
    charts.value.timeChart = timeChart
  }
}

// 监听窗口 resize
const handleResize = () => {
  Object.values(charts.value).forEach(chart => chart.resize())
}

// 监听搜索输入变化
watch(searchQuery, (newQuery) => {
  if (newQuery.trim()) {
    // 防抖处理
    const timeoutId = setTimeout(() => {
      // 这里不再自动搜索，而是等待用户点击搜索按钮
    }, 500)
    
    return () => clearTimeout(timeoutId)
  } else {
    searchResults.value = null
  }
})

// 初始化
onMounted(() => {
  fetchData()
  window.addEventListener('resize', handleResize)
})

// 清理
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  // 销毁所有图表
  Object.values(charts.value).forEach(chart => chart.dispose())
})
</script>

<template>
  <div class="dashboard-container">
    <!-- 顶部KPI卡片 -->
    <div v-if="!showVarietyPanel" class="kpi-section">
      <div class="kpi-card glass-card">
        <div class="kpi-content">
          <h2 class="kpi-label">本月新增</h2>
          <div v-if="loading" class="kpi-loading">加载中...</div>
          <div v-else class="kpi-value fade-in">{{ kpiData.new || 0 }}</div>
        </div>
      </div>
      
      <div class="kpi-card glass-card">
        <div class="kpi-content">
          <h2 class="kpi-label">本月转A</h2>
          <div v-if="loading" class="kpi-loading">加载中...</div>
          <div v-else class="kpi-value fade-in">{{ kpiData.transfer_a || 0 }}</div>
        </div>
      </div>
    </div>
    
    <!-- 错误提示 -->
    <div v-if="error" class="error-message">
      {{ error }}
      <button class="retry-button" @click="fetchData">重试</button>
    </div>
    
    <!-- 搜索区域 -->
    <div v-if="!showVarietyPanel" class="search-section">
      <div class="search-container">
        <h2 class="search-title">双向穿透搜索</h2>
        <SearchPanel 
          :loading="searchLoading"
          @search="handleSearch"
          @selectHotword="handleHotwordClick"
        />
        <p class="search-hint">
          品种查厂家：了解谁在生产相同品种<br/>
          厂家查品种：了解竞争对手的产品布局
        </p>
      </div>
    </div>
    
    <!-- 搜索错误提示 -->
    <div v-if="searchError" class="error-message">
      {{ searchError }}
    </div>
    
    <!-- 品种深度分析错误提示 -->
    <div v-if="varietyError" class="error-message">
      {{ varietyError }}
    </div>
    
    <!-- 搜索结果 -->
    <div v-if="showSkeleton" class="results-section">
      <div class="skeleton-grid">
        <div v-for="i in 6" :key="i" class="skeleton-card">
          <div class="skeleton-item skeleton-title"></div>
          <div class="skeleton-item skeleton-content"></div>
          <div class="skeleton-item skeleton-content"></div>
        </div>
      </div>
    </div>
    
    <!-- 品种深度分析面板 -->
    <div v-else-if="showVarietyPanel && varietyIntelligence" class="variety-intelligence-panel">
      <div class="variety-header">
        <h1 class="variety-title">{{ varietyIntelligence.variety_name }}</h1>
        <button class="back-button" @click="showVarietyPanel = false">
          返回搜索
        </button>
      </div>
      
      <div class="charts-grid">
        <div class="chart-card">
          <div id="statusDistributionChart" class="chart-container"></div>
        </div>
        <div class="chart-card">
          <div id="sourceDistributionChart" class="chart-container"></div>
        </div>
        <div class="chart-card full-width">
          <div id="timeDistributionChart" class="chart-container"></div>
        </div>
      </div>
      
      <div class="companies-section">
        <h2 class="section-title">关联厂家</h2>
        <div class="companies-grid">
          <div 
            v-for="(company, index) in varietyIntelligence.related_companies" 
            :key="index"
            class="company-card fade-in"
            :style="{ animationDelay: `${index * 0.1}s` }"
            @click="handleCompanyClick(company.name)"
          >
            <div class="company-card-header">
              <h3 class="company-name">{{ company.name }}</h3>
            </div>
            <div class="company-card-body">
              <div class="company-info">
                <span class="info-label">所在地：</span>
                <span class="info-value">{{ company.location || '未知' }}</span>
              </div>
              <div class="company-info">
                <span class="info-label">状态：</span>
                <span class="info-value status">{{ company.status }}</span>
              </div>
              <div class="company-info">
                <span class="info-label">登记号：</span>
                <span class="info-value">{{ company.registration_number }}</span>
              </div>
              <div class="company-info">
                <span class="info-label">更新日期：</span>
                <span class="info-value">{{ company.update_date || '未知' }}</span>
              </div>
            </div>
            <div class="company-card-footer">
              <span class="click-hint">点击查看品种版图</span>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 搜索结果（厂家的品种版图） -->
    <div v-else-if="searchResults" class="results-section">
      <div class="results-header">
        <h2 class="results-title">
          {{ searchResults.type === 'variety' ? '相关厂家' : '相关品种' }}
        </h2>
        <p class="results-count">
          共找到 {{ searchResults.type === 'variety' ? searchResults.companies.length : searchResults.varieties.length }} 条结果
        </p>
      </div>
      
      <div class="results-grid">
        <!-- 品种搜厂家结果 -->
        <div v-if="searchResults.type === 'variety'" class="results-content">
          <div 
            v-for="(company, index) in searchResults.companies" 
            :key="index"
            class="result-card fade-in"
            :style="{ animationDelay: `${index * 0.1}s` }"
            @click="handleCompanyClick(company.name)"
          >
            <div class="result-card-header">
              <h3 class="company-name">{{ company.name }}</h3>
            </div>
            <div class="result-card-body">
              <div class="company-info">
                <span class="info-label">所在地：</span>
                <span class="info-value">{{ company.location || '未知' }}</span>
              </div>
              <div class="company-info">
                <span class="info-label">状态：</span>
                <span class="info-value status">{{ company.status }}</span>
              </div>
            </div>
            <div class="result-card-footer">
              <span class="click-hint">点击查看品种版图</span>
            </div>
          </div>
        </div>
        
        <!-- 厂家搜品种结果 -->
        <div v-else-if="searchResults.type === 'company'" class="results-content">
          <div 
            v-for="(variety, index) in searchResults.varieties" 
            :key="index"
            class="result-card fade-in"
            :style="{ animationDelay: `${index * 0.1}s` }"
          >
            <div class="result-card-header">
              <h3 class="variety-name">{{ variety.name }}</h3>
            </div>
            <div class="result-card-body">
              <div class="variety-info">
                <span class="info-label">登记号：</span>
                <span class="info-value">{{ variety.registration_number }}</span>
              </div>
              <div class="variety-info">
                <span class="info-label">审批状态：</span>
                <span class="info-value status">{{ variety.status }}</span>
              </div>
              <div class="variety-info">
                <span class="info-label">更新日期：</span>
                <span class="info-value">{{ variety.update_date || '未知' }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dashboard-container {
  max-width: var(--max-width);
  margin: 0 auto;
  padding: var(--spacing-lg);
}

/* KPI部分 */
.kpi-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: var(--spacing-lg);
  margin-bottom: var(--spacing-xxl);
}

.kpi-card {
  border-radius: var(--border-radius-lg);
  padding: var(--spacing-xl);
  transition: all var(--transition-normal);
}

.glass-card {
  background: rgba(30, 30, 30, 0.8);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
}

.kpi-content {
  text-align: center;
}

.kpi-label {
  font-size: var(--font-size-md);
  font-weight: 500;
  color: rgba(255, 255, 255, 0.8);
  margin-bottom: var(--spacing-md);
}

.kpi-value {
  font-size: var(--font-size-xxl);
  font-weight: 700;
  color: white;
  line-height: 1.2;
}

.kpi-loading {
  font-size: var(--font-size-lg);
  color: rgba(255, 255, 255, 0.6);
  animation: pulse 1.5s infinite;
}

/* 搜索部分 */
.search-section {
  margin-bottom: var(--spacing-xl);
}

.search-container {
  background-color: var(--bg-primary);
  border-radius: var(--border-radius-lg);
  box-shadow: var(--shadow-md);
  padding: var(--spacing-xl);
  text-align: center;
}

.search-title {
  font-size: var(--font-size-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--spacing-lg);
}

.search-input-wrapper {
  position: relative;
  max-width: 600px;
  margin: 0 auto var(--spacing-md);
}

.search-input {
  width: 100%;
  padding: var(--spacing-md) var(--spacing-lg);
  border: 2px solid var(--border-color);
  border-radius: var(--border-radius-full);
  font-size: var(--font-size-md);
  transition: all var(--transition-normal);
}

.search-input:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.search-spinner {
  position: absolute;
  right: var(--spacing-md);
  top: 50%;
  transform: translateY(-50%);
  width: 20px;
  height: 20px;
  border: 2px solid var(--bg-tertiary);
  border-top: 2px solid var(--primary-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.search-hint {
  font-size: var(--font-size-sm);
  color: var(--text-light);
  line-height: 1.4;
}

/* 结果部分 */
.results-section {
  margin-top: var(--spacing-xl);
}

.results-header {
  margin-bottom: var(--spacing-lg);
}

.results-title {
  font-size: var(--font-size-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--spacing-xs);
}

.results-count {
  font-size: var(--font-size-sm);
  color: var(--text-light);
  margin-bottom: 0;
}

.results-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: var(--spacing-lg);
}

.result-card {
  background-color: var(--bg-primary);
  border-radius: var(--border-radius-md);
  box-shadow: var(--shadow-sm);
  padding: var(--spacing-lg);
  transition: all var(--transition-normal);
}

.result-card:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.result-card-header {
  margin-bottom: var(--spacing-md);
  border-bottom: 1px solid var(--border-color);
  padding-bottom: var(--spacing-sm);
}

.company-name,
.variety-name {
  font-size: var(--font-size-md);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 0;
}

.company-info,
.variety-info {
  margin-bottom: var(--spacing-sm);
  font-size: var(--font-size-sm);
}

.info-label {
  color: var(--text-secondary);
  font-weight: 500;
}

.info-value {
  color: var(--text-primary);
}

.info-value.status {
  padding: 2px 8px;
  border-radius: var(--border-radius-sm);
  font-size: var(--font-size-xs);
  font-weight: 500;
  background-color: rgba(102, 126, 234, 0.1);
  color: var(--primary-color);
}

/* 骨架屏 */
.skeleton-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: var(--spacing-lg);
}

.skeleton-card {
  background-color: var(--bg-primary);
  border-radius: var(--border-radius-md);
  box-shadow: var(--shadow-sm);
  padding: var(--spacing-lg);
}

.skeleton-item {
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: var(--border-radius-sm);
  margin-bottom: var(--spacing-sm);
}

.skeleton-title {
  height: 20px;
  width: 70%;
  margin-bottom: var(--spacing-md);
}

.skeleton-content {
  height: 16px;
  width: 90%;
}

/* 错误提示 */
.error-message {
  background-color: rgba(244, 67, 54, 0.1);
  color: var(--error-color);
  padding: var(--spacing-md);
  border-radius: var(--border-radius-md);
  margin: var(--spacing-md) 0;
  font-size: var(--font-size-sm);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.retry-button {
  background-color: var(--error-color);
  color: white;
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--border-radius-sm);
  font-size: var(--font-size-xs);
  font-weight: 500;
  transition: all var(--transition-fast);
}

.retry-button:hover {
  background-color: #d32f2f;
}

/* 动画效果 */
@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

@keyframes pulse {
  0% { opacity: 1; }
  50% { opacity: 0.5; }
  100% { opacity: 1; }
}

@keyframes shimmer {
  0% { background-position: -200% 0; }
  100% { background-position: 200% 0; }
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.fade-in {
  animation: fadeIn 0.5s ease-out forwards;
}

/* 品种深度分析面板样式 */
.variety-intelligence-panel {
  width: 100%;
  max-width: var(--max-width);
  margin: 0 auto;
  padding: var(--spacing-lg);
}

.variety-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-xl);
  padding-bottom: var(--spacing-md);
  border-bottom: 1px solid var(--border-color);
}

.variety-title {
  font-size: var(--font-size-2xl);
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.back-button {
  background-color: var(--bg-secondary);
  color: var(--text-primary);
  padding: var(--spacing-sm) var(--spacing-md);
  border-radius: var(--border-radius);
  font-size: var(--font-size-sm);
  transition: all var(--transition-fast);
}

.back-button:hover {
  background-color: var(--bg-tertiary);
  transform: translateY(-1px);
}

.charts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-xl);
}

.chart-card {
  background-color: white;
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  padding: var(--spacing-md);
  transition: all var(--transition-fast);
}

.chart-card:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.chart-card.full-width {
  grid-column: span 2;
}

.chart-container {
  width: 100%;
  height: 300px;
}

.companies-section {
  margin-bottom: var(--spacing-xl);
}

.section-title {
  font-size: var(--font-size-xl);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--spacing-md);
  padding-bottom: var(--spacing-sm);
  border-bottom: 1px solid var(--border-color);
}

.companies-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: var(--spacing-md);
}

.company-card {
  background-color: white;
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  padding: var(--spacing-md);
  transition: all var(--transition-fast);
  cursor: pointer;
}

.company-card:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.company-card-header {
  margin-bottom: var(--spacing-sm);
}

.company-card-body {
  margin-bottom: var(--spacing-sm);
}

.company-card-footer {
  margin-top: var(--spacing-sm);
  padding-top: var(--spacing-sm);
  border-top: 1px solid var(--border-color);
  font-size: var(--font-size-sm);
  color: var(--primary-color);
  text-align: center;
}

.click-hint {
  cursor: pointer;
}

.click-hint:hover {
  text-decoration: underline;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .dashboard-container {
    padding: var(--spacing-md);
  }
  
  .kpi-section {
    grid-template-columns: 1fr;
    gap: var(--spacing-md);
  }
  
  .kpi-card {
    padding: var(--spacing-lg);
  }
  
  .kpi-value {
    font-size: var(--font-size-xl);
  }
  
  .search-input-wrapper {
    max-width: 100%;
  }
  
  .results-grid {
    grid-template-columns: 1fr;
    gap: var(--spacing-md);
  }
  
  .skeleton-grid {
    grid-template-columns: 1fr;
    gap: var(--spacing-md);
  }
  
  /* 品种深度分析面板响应式 */
  .variety-intelligence-panel {
    padding: var(--spacing-md);
  }
  
  .variety-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--spacing-sm);
  }
  
  .charts-grid {
    grid-template-columns: 1fr;
  }
  
  .chart-card.full-width {
    grid-column: span 1;
  }
  
  .chart-container {
    height: 250px;
  }
  
  .companies-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .kpi-label {
    font-size: var(--font-size-sm);
  }
  
  .kpi-value {
    font-size: var(--font-size-lg);
  }
  
  .search-container {
    padding: var(--spacing-lg);
  }
  
  .result-card {
    padding: var(--spacing-md);
  }
}
</style>