<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'
import axios from 'axios'

const fileInput = ref(null)
const selectedFile = ref(null)
const uploadProgress = ref(0)
const isUploading = ref(false)
const analysisResults = ref(null)
const loading = ref(false)
const error = ref(null)
const charts = ref({})

const handleFileChange = (event) => {
  const file = event.target.files[0]
  if (file) {
    selectedFile.value = file
  }
}

const uploadFile = async () => {
  if (!selectedFile.value) {
    error.value = '请选择要上传的Excel文件'
    return
  }

  const formData = new FormData()
  formData.append('file', selectedFile.value)

  uploadProgress.value = 0
  isUploading.value = true
  error.value = null

  try {
    const response = await axios.post('/api/v1/analyze/excel', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      },
      onUploadProgress: (progressEvent) => {
        if (progressEvent.total) {
          uploadProgress.value = Math.round((progressEvent.loaded * 100) / progressEvent.total)
        }
      }
    })

    if (response.data.success) {
      await fetchAnalysisResults()
    } else {
      error.value = response.data.message || '分析失败'
    }
  } catch (err) {
    error.value = '上传失败，请稍后重试'
    console.error('上传失败:', err)
  } finally {
    isUploading.value = false
  }
}

const fetchAnalysisResults = async () => {
  loading.value = true
  error.value = null

  try {
    const response = await axios.get('/api/v1/analyze/results')
    
    if (response.data.success) {
      analysisResults.value = response.data.data
      initCharts()
    } else {
      error.value = response.data.message || '获取分析结果失败'
    }
  } catch (err) {
    error.value = '获取分析结果失败，请稍后重试'
    console.error('获取分析结果失败:', err)
  } finally {
    loading.value = false
  }
}

const initCharts = () => {
  if (!analysisResults.value) return

  // 销毁现有图表
  Object.values(charts.value).forEach(chart => chart.dispose())
  charts.value = {}

  // 初始化审批结果分布饼图
  if (analysisResults.value.approval_distribution) {
    const approvalChart = echarts.init(document.getElementById('approvalChart'))
    approvalChart.setOption({
      title: {
        text: '审批结果分布',
        left: 'center'
      },
      tooltip: {
        trigger: 'item',
        formatter: '{a} <br/>{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        left: 'left',
        data: Object.keys(analysisResults.value.approval_distribution)
      },
      series: [
        {
          name: '审批结果',
          type: 'pie',
          radius: '50%',
          data: Object.entries(analysisResults.value.approval_distribution).map(([name, value]) => ({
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
    charts.value.approvalChart = approvalChart
  }

  // 初始化申请类型分布饼图
  if (analysisResults.value.application_type_distribution) {
    const typeChart = echarts.init(document.getElementById('typeChart'))
    typeChart.setOption({
      title: {
        text: '申请类型分布',
        left: 'center'
      },
      tooltip: {
        trigger: 'item',
        formatter: '{a} <br/>{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        left: 'left',
        data: Object.keys(analysisResults.value.application_type_distribution)
      },
      series: [
        {
          name: '申请类型',
          type: 'pie',
          radius: '50%',
          data: Object.entries(analysisResults.value.application_type_distribution).map(([name, value]) => ({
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
    charts.value.typeChart = typeChart
  }

  // 初始化年度趋势折线图
  if (analysisResults.value.yearly_trend) {
    const trendChart = echarts.init(document.getElementById('trendChart'))
    trendChart.setOption({
      title: {
        text: '年度注册趋势',
        left: 'center'
      },
      tooltip: {
        trigger: 'axis'
      },
      legend: {
        data: ['注册数量'],
        bottom: 0
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '15%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: Object.keys(analysisResults.value.yearly_trend)
      },
      yAxis: {
        type: 'value'
      },
      series: [
        {
          name: '注册数量',
          type: 'line',
          data: Object.values(analysisResults.value.yearly_trend),
          smooth: true,
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              {
                offset: 0,
                color: 'rgba(102, 126, 234, 0.5)'
              },
              {
                offset: 1,
                color: 'rgba(102, 126, 234, 0.1)'
              }
            ])
          }
        }
      ]
    })
    charts.value.trendChart = trendChart
  }

  // 初始化省份分布柱状图
  if (analysisResults.value.province_distribution) {
    const provinceChart = echarts.init(document.getElementById('provinceChart'))
    const provinceData = Object.entries(analysisResults.value.province_distribution)
      .sort(([,a], [,b]) => b - a)
      .slice(0, 10)
    
    provinceChart.setOption({
      title: {
        text: '省份分布TOP10',
        left: 'center'
      },
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'shadow'
        }
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '15%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: provinceData.map(([name]) => name),
        axisLabel: {
          interval: 0,
          rotate: 45
        }
      },
      yAxis: {
        type: 'value'
      },
      series: [
        {
          name: '注册数量',
          type: 'bar',
          data: provinceData.map(([, value]) => value),
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              {
                offset: 0,
                color: 'rgba(118, 75, 162, 1)'
              },
              {
                offset: 1,
                color: 'rgba(118, 75, 162, 0.6)'
              }
            ])
          }
        }
      ]
    })
    charts.value.provinceChart = provinceChart
  }
}

const handleResize = () => {
  Object.values(charts.value).forEach(chart => chart.resize())
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
  fetchAnalysisResults()
})
</script>

<template>
  <div class="analyze-dashboard">
    <div class="analyze-header">
      <h1 class="analyze-title">数据分析</h1>
    </div>

    <div class="upload-section">
      <div class="card">
        <h2 class="section-title">文件上传</h2>
        <div class="upload-content">
          <input 
            ref="fileInput" 
            type="file" 
            accept=".xlsx,.xls" 
            @change="handleFileChange"
            class="file-input"
          />
          <label for="fileInput" class="file-label">
            <span v-if="selectedFile">已选择: {{ selectedFile.name }}</span>
            <span v-else>点击选择Excel文件</span>
          </label>
          <button 
            class="upload-button" 
            @click="uploadFile"
            :disabled="isUploading || !selectedFile"
          >
            <span v-if="isUploading">上传中...</span>
            <span v-else>开始分析</span>
          </button>
        </div>
        
        <div v-if="isUploading" class="progress-container">
          <div class="progress-bar">
            <div 
              class="progress-fill" 
              :style="{ width: `${uploadProgress}%` }"
            ></div>
          </div>
          <span class="progress-text">{{ uploadProgress }}%</span>
        </div>
      </div>
    </div>

    <div v-if="error" class="error-message">
      {{ error }}
    </div>

    <div v-if="loading" class="loading-container">
      <div class="loading-spinner"></div>
      <p class="loading-text">加载中...</p>
    </div>

    <div v-if="analysisResults" class="results-section">
      <div class="stats-grid">
        <div class="stat-card">
          <h3 class="stat-title">总注册数</h3>
          <p class="stat-value">{{ analysisResults.total_registrations }}</p>
        </div>
        <div class="stat-card">
          <h3 class="stat-title">通过数量</h3>
          <p class="stat-value">{{ analysisResults.approved_count }}</p>
        </div>
        <div class="stat-card">
          <h3 class="stat-title">通过率</h3>
          <p class="stat-value">{{ analysisResults.approval_rate }}</p>
        </div>
        <div class="stat-card">
          <h3 class="stat-title">分析时间</h3>
          <p class="stat-value">{{ analysisResults.analysis_time }}</p>
        </div>
      </div>

      <div class="charts-grid">
        <div class="chart-card">
          <div id="approvalChart" class="chart-container"></div>
        </div>
        <div class="chart-card">
          <div id="typeChart" class="chart-container"></div>
        </div>
        <div class="chart-card full-width">
          <div id="trendChart" class="chart-container"></div>
        </div>
        <div class="chart-card full-width">
          <div id="provinceChart" class="chart-container"></div>
        </div>
      </div>

      <div class="data-tables">
        <div class="card">
          <h2 class="section-title">热门品种TOP20</h2>
          <div class="table-container">
            <table class="data-table">
              <thead>
                <tr>
                  <th>排名</th>
                  <th>品种名称</th>
                  <th>注册数量</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(item, index) in analysisResults.top_varieties" :key="index">
                  <td>{{ index + 1 }}</td>
                  <td>{{ item.name }}</td>
                  <td>{{ item.count }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="card">
          <h2 class="section-title">热门企业TOP20</h2>
          <div class="table-container">
            <table class="data-table">
              <thead>
                <tr>
                  <th>排名</th>
                  <th>企业名称</th>
                  <th>注册数量</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(item, index) in analysisResults.top_companies" :key="index">
                  <td>{{ index + 1 }}</td>
                  <td>{{ item.name }}</td>
                  <td>{{ item.count }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.analyze-dashboard {
  max-width: var(--max-width);
  margin: 0 auto;
}

.analyze-header {
  margin-bottom: var(--spacing-xl);
}

.analyze-title {
  font-size: var(--font-size-xl);
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 0;
}

.upload-section {
  margin-bottom: var(--spacing-xl);
}

.section-title {
  font-size: var(--font-size-lg);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--spacing-lg);
}

.upload-content {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-md);
}

.file-input {
  display: none;
}

.file-label {
  flex: 1;
  background-color: var(--bg-secondary);
  border: 2px dashed var(--border-color);
  border-radius: var(--border-radius-md);
  padding: var(--spacing-lg);
  text-align: center;
  cursor: pointer;
  transition: all var(--transition-normal);
}

.file-label:hover {
  border-color: var(--primary-color);
  background-color: rgba(102, 126, 234, 0.05);
}

.upload-button {
  background-color: var(--primary-color);
  color: white;
  padding: var(--spacing-sm) var(--spacing-lg);
  border-radius: var(--border-radius-md);
  font-size: var(--font-size-sm);
  font-weight: 500;
  transition: all var(--transition-normal);
}

.upload-button:hover:not(:disabled) {
  background-color: var(--primary-dark);
  transform: translateY(-2px);
}

.upload-button:disabled {
  background-color: var(--bg-tertiary);
  cursor: not-allowed;
}

.progress-container {
  margin-top: var(--spacing-md);
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
}

.progress-bar {
  flex: 1;
  height: 8px;
  background-color: var(--bg-secondary);
  border-radius: var(--border-radius-full);
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background-color: var(--primary-color);
  border-radius: var(--border-radius-full);
  transition: width var(--transition-normal);
}

.progress-text {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  min-width: 40px;
}

.error-message {
  background-color: rgba(244, 67, 54, 0.1);
  color: var(--error-color);
  padding: var(--spacing-md);
  border-radius: var(--border-radius-md);
  margin-bottom: var(--spacing-lg);
  font-size: var(--font-size-sm);
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-xxl);
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid var(--bg-tertiary);
  border-top: 4px solid var(--primary-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: var(--spacing-md);
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-text {
  color: var(--text-secondary);
}

.results-section {
  margin-top: var(--spacing-xl);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--spacing-lg);
  margin-bottom: var(--spacing-xl);
}

.stat-card {
  background-color: var(--bg-primary);
  border-radius: var(--border-radius-md);
  box-shadow: var(--shadow-sm);
  padding: var(--spacing-lg);
  text-align: center;
  transition: all var(--transition-normal);
  border-top: 4px solid var(--primary-color);
}

.stat-card:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-4px);
}

.stat-title {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin-bottom: var(--spacing-sm);
}

.stat-value {
  font-size: var(--font-size-xl);
  font-weight: 700;
  color: var(--primary-color);
  margin-bottom: 0;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(450px, 1fr));
  gap: var(--spacing-lg);
  margin-bottom: var(--spacing-xl);
}

.chart-card {
  background-color: var(--bg-primary);
  border-radius: var(--border-radius-md);
  box-shadow: var(--shadow-sm);
  padding: var(--spacing-lg);
  transition: all var(--transition-normal);
}

.chart-card:hover {
  box-shadow: var(--shadow-md);
}

.chart-card.full-width {
  grid-column: 1 / -1;
}

.chart-container {
  width: 100%;
  height: 400px;
}

.data-tables {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(450px, 1fr));
  gap: var(--spacing-lg);
  margin-top: var(--spacing-xl);
}

.table-container {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: var(--spacing-sm);
  text-align: left;
  border-bottom: 1px solid var(--border-color);
}

.data-table th {
  background-color: var(--bg-secondary);
  font-weight: 600;
  color: var(--text-primary);
}

.data-table tr:hover {
  background-color: var(--bg-secondary);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .upload-content {
    flex-direction: column;
    align-items: stretch;
  }
  
  .charts-grid {
    grid-template-columns: 1fr;
  }
  
  .chart-container {
    height: 300px;
  }
  
  .data-tables {
    grid-template-columns: 1fr;
  }
  
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .chart-container {
    height: 250px;
  }
}
</style>