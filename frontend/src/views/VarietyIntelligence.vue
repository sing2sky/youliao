<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import axios from 'axios'
import * as echarts from 'echarts'

// API基础URL
const API_BASE_URL = 'http://localhost:8000'

// 状态管理
const varietyName = ref('司美格鲁肽')
const analysisData = ref(null)
const loading = ref(false)
const error = ref(null)
const charts = ref({})

// 图表实例
const chartInstances = ref({})

// 获取品种分析数据
const fetchVarietyAnalysis = async (name) => {
  loading.value = true
  error.value = null
  
  try {
    const response = await axios.get(`${API_BASE_URL}/api/v1/variety/analysis`, {
      params: { name }
    })
    
    if (response.data.code === 200) {
      analysisData.value = response.data.data
      initCharts()
    } else {
      error.value = response.data.message || '获取数据失败'
    }
  } catch (err) {
    error.value = '获取数据失败，请稍后重试'
    console.error('获取数据失败:', err)
  } finally {
    loading.value = false
  }
}

// 初始化图表
const initCharts = () => {
  if (!analysisData.value) return
  
  // 销毁现有图表实例
  Object.values(chartInstances.value).forEach(instance => {
    instance.dispose()
  })
  chartInstances.value = {}
  
  // 初始化状态分布图表
  initStatusChart()
  
  // 初始化来源分布图表
  initSourceChart()
  
  // 初始化年份分布图表
  initYearlyChart()
}

// 初始化状态分布图表
const initStatusChart = () => {
  const chartDom = document.getElementById('statusChart')
  if (!chartDom) return
  
  const instance = echarts.init(chartDom)
  chartInstances.value.status = instance
  
  const statusData = analysisData.value.status_distribution
  const data = [
    { value: statusData.A || 0, name: '已获批 (A)' },
    { value: statusData.I || 0, name: '审批中 (I)' }
  ]
  
  const option = {
    backgroundColor: 'transparent',
    title: {
      text: '状态分布',
      left: 'center',
      top: 10,
      textStyle: {
        color: '#fff',
        fontSize: 14
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 'left',
      textStyle: {
        color: '#ccc'
      }
    },
    series: [
      {
        name: '状态',
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: 'rgba(30, 30, 30, 0.8)',
          borderWidth: 2
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: '18',
            fontWeight: 'bold',
            color: '#fff'
          }
        },
        labelLine: {
          show: false
        },
        data: data,
        color: [
          new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(255, 215, 0, 0.8)' },
            { offset: 1, color: 'rgba(255, 215, 0, 0.4)' }
          ]),
          new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(30, 144, 255, 0.8)' },
            { offset: 1, color: 'rgba(30, 144, 255, 0.4)' }
          ])
        ]
      }
    ]
  }
  
  instance.setOption(option)
}

// 初始化来源分布图表
const initSourceChart = () => {
  const chartDom = document.getElementById('sourceChart')
  if (!chartDom) return
  
  const instance = echarts.init(chartDom)
  chartInstances.value.source = instance
  
  const sourceData = analysisData.value.source_distribution
  const data = [
    { value: sourceData.domestic || 0, name: '国产' },
    { value: sourceData.foreign || 0, name: '进口' }
  ]
  
  const option = {
    backgroundColor: 'transparent',
    title: {
      text: '血统分布',
      left: 'center',
      top: 10,
      textStyle: {
        color: '#fff',
        fontSize: 14
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      left: 'left',
      textStyle: {
        color: '#ccc'
      }
    },
    series: [
      {
        name: '血统',
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: 'rgba(30, 30, 30, 0.8)',
          borderWidth: 2
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: '18',
            fontWeight: 'bold',
            color: '#fff'
          }
        },
        labelLine: {
          show: false
        },
        data: data,
        color: [
          new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(75, 192, 192, 0.8)' },
            { offset: 1, color: 'rgba(75, 192, 192, 0.4)' }
          ]),
          new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(153, 102, 255, 0.8)' },
            { offset: 1, color: 'rgba(153, 102, 255, 0.4)' }
          ])
        ]
      }
    ]
  }
  
  instance.setOption(option)
}

// 初始化年份分布图表
const initYearlyChart = () => {
  const chartDom = document.getElementById('yearlyChart')
  if (!chartDom) return
  
  const instance = echarts.init(chartDom)
  chartInstances.value.yearly = instance
  
  const yearlyData = analysisData.value.yearly_distribution
  const years = Object.keys(yearlyData).sort()
  const counts = years.map(year => yearlyData[year])
  
  const option = {
    backgroundColor: 'transparent',
    title: {
      text: '年份分布',
      left: 'center',
      top: 10,
      textStyle: {
        color: '#fff',
        fontSize: 14
      }
    },
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['申报数量'],
      textStyle: {
        color: '#ccc'
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: years,
      axisLabel: {
        color: '#ccc'
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(200, 200, 200, 0.3)'
        }
      }
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        color: '#ccc'
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(200, 200, 200, 0.3)'
        }
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(200, 200, 200, 0.1)'
        }
      }
    },
    series: [
      {
        name: '申报数量',
        type: 'line',
        stack: 'Total',
        smooth: true,
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(255, 99, 132, 0.6)' },
            { offset: 1, color: 'rgba(255, 99, 132, 0.1)' }
          ])
        },
        lineStyle: {
          color: 'rgba(255, 99, 132, 0.8)',
          width: 3
        },
        emphasis: {
          focus: 'series'
        },
        data: counts
      }
    ]
  }
  
  instance.setOption(option)
}

// 处理窗口大小变化
const handleResize = () => {
  Object.values(chartInstances.value).forEach(instance => {
    instance.resize()
  })
}

// 处理品种名称变化
const handleVarietyChange = () => {
  fetchVarietyAnalysis(varietyName.value)
}

// 生命周期钩子
onMounted(() => {
  fetchVarietyAnalysis(varietyName.value)
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  // 销毁图表实例
  Object.values(chartInstances.value).forEach(instance => {
    instance.dispose()
  })
})

// 监听品种名称变化
watch(varietyName, (newName) => {
  if (newName) {
    fetchVarietyAnalysis(newName)
  }
})
</script>

<template>
  <div class="variety-intelligence">
    <div class="header">
      <h1 class="title">品种深度穿透看板</h1>
      <div class="search-container">
        <input 
          v-model="varietyName" 
          type="text" 
          placeholder="输入品种名称..."
          class="search-input"
        />
        <button 
          @click="handleVarietyChange"
          :disabled="loading"
          class="search-button"
        >
          {{ loading ? '搜索中...' : '搜索' }}
        </button>
      </div>
    </div>
    
    <div v-if="loading" class="loading-container">
      <div class="loading-spinner"></div>
      <p class="loading-text">加载中...</p>
    </div>
    
    <div v-else-if="error" class="error-container">
      <p class="error-text">{{ error }}</p>
      <button @click="handleVarietyChange" class="retry-button">重试</button>
    </div>
    
    <div v-else-if="analysisData" class="content">
      <!-- 顶部三联卡片 -->
      <div class="charts-grid">
        <div class="chart-card">
          <div id="statusChart" class="chart-container"></div>
        </div>
        <div class="chart-card">
          <div id="sourceChart" class="chart-container"></div>
        </div>
        <div class="chart-card full-width">
          <div id="yearlyChart" class="chart-container"></div>
        </div>
      </div>
      
      <!-- 底部极简列表 -->
      <div class="records-section">
        <h2 class="section-title">关联记录</h2>
        <div class="records-table">
          <div class="table-header">
            <div class="table-cell registration-number">登记号</div>
            <div class="table-cell enterprise">企业</div>
            <div class="table-cell status">状态</div>
            <div class="table-cell date">日期</div>
          </div>
          <div class="table-body">
            <div 
              v-for="(record, index) in analysisData.related_records" 
              :key="index"
              class="table-row"
            >
              <div class="table-cell registration-number">{{ record.registration_number }}</div>
              <div class="table-cell enterprise">{{ record.enterprise }}</div>
              <div class="table-cell status">
                <span :class="['status-badge', record.status.toLowerCase()]">
                  {{ record.status === 'A' ? '已获批' : record.status === 'I' ? '审批中' : record.status }}
                </span>
              </div>
              <div class="table-cell date">{{ record.date }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.variety-intelligence {
  min-height: 100vh;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  color: #fff;
  padding: 20px;
}

.header {
  margin-bottom: 30px;
  text-align: center;
}

.title {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 20px;
  background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.search-container {
  display: flex;
  justify-content: center;
  gap: 10px;
  max-width: 600px;
  margin: 0 auto;
}

.search-input {
  flex: 1;
  padding: 12px 20px;
  border: 2px solid rgba(255, 255, 255, 0.2);
  border-radius: 25px;
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  font-size: 16px;
  transition: all 0.3s ease;
}

.search-input:focus {
  outline: none;
  border-color: #4facfe;
  box-shadow: 0 0 20px rgba(79, 172, 254, 0.3);
}

.search-button {
  padding: 12px 24px;
  border: none;
  border-radius: 25px;
  background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.search-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(79, 172, 254, 0.4);
}

.search-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 4px solid rgba(255, 255, 255, 0.1);
  border-top: 4px solid #4facfe;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 20px;
}

.loading-text {
  font-size: 16px;
  color: #ccc;
}

.error-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  text-align: center;
}

.error-text {
  font-size: 16px;
  color: #ff6b6b;
  margin-bottom: 20px;
}

.retry-button {
  padding: 10px 20px;
  border: none;
  border-radius: 20px;
  background: #ff6b6b;
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.retry-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(255, 107, 107, 0.4);
}

.content {
  max-width: 1200px;
  margin: 0 auto;
}

.charts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 40px;
}

.chart-card {
  background: rgba(30, 30, 30, 0.6);
  backdrop-filter: blur(10px);
  border-radius: 15px;
  padding: 20px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.1);
  transition: all 0.3s ease;
}

.chart-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.4);
}

.chart-card.full-width {
  grid-column: span 2;
}

.chart-container {
  width: 100%;
  height: 300px;
}

.records-section {
  background: rgba(30, 30, 30, 0.6);
  backdrop-filter: blur(10px);
  border-radius: 15px;
  padding: 20px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 20px;
  color: #fff;
  padding-bottom: 10px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.records-table {
  width: 100%;
  overflow-x: auto;
}

.table-header {
  display: grid;
  grid-template-columns: 200px 1fr 100px 150px;
  gap: 10px;
  padding: 15px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px 10px 0 0;
  font-weight: 600;
  color: #ccc;
  font-size: 14px;
}

.table-row {
  display: grid;
  grid-template-columns: 200px 1fr 100px 150px;
  gap: 10px;
  padding: 15px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  transition: all 0.2s ease;
}

.table-row:hover {
  background: rgba(255, 255, 255, 0.03);
}

.table-cell {
  align-self: center;
  color: #fff;
  font-size: 14px;
}

.table-cell.registration-number {
  font-family: monospace;
}

.status-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
}

.status-badge.a {
  background: rgba(255, 215, 0, 0.2);
  color: #ffd700;
}

.status-badge.i {
  background: rgba(30, 144, 255, 0.2);
  color: #1e90ff;
}

.status-badge.n {
  background: rgba(255, 99, 132, 0.2);
  color: #ff6384;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .charts-grid {
    grid-template-columns: 1fr;
  }
  
  .chart-card.full-width {
    grid-column: span 1;
  }
  
  .chart-container {
    height: 250px;
  }
  
  .table-header,
  .table-row {
    grid-template-columns: 1fr;
    gap: 5px;
  }
  
  .search-container {
    flex-direction: column;
    padding: 0 20px;
  }
  
  .header {
    padding: 0 20px;
  }
}

/* 动画 */
@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}
</style>
