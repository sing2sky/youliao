<script setup>
import { ref } from 'vue'
import Dashboard from './views/Dashboard.vue'
import AnalyzeDashboard from './views/AnalyzeDashboard.vue'
import VarietyIntelligence from './views/VarietyIntelligence.vue'

const activeTab = ref('dashboard')
</script>

<template>
  <div class="app-container">
    <header class="app-header">
      <div class="app-header-content">
        <div class="app-brand">
          <h1 class="app-title">原料情报局</h1>
          <p class="app-subtitle">CDE药品注册数据管理系统</p>
        </div>
        <nav class="app-nav">
          <button 
            @click="activeTab = 'dashboard'" 
            :class="['nav-button', { active: activeTab === 'dashboard' }]"
          >
            仪表盘
          </button>
          <button 
            @click="activeTab = 'analyze'" 
            :class="['nav-button', { active: activeTab === 'analyze' }]"
          >
            数据分析
          </button>
          <button 
            @click="activeTab = 'variety'" 
            :class="['nav-button', { active: activeTab === 'variety' }]"
          >
            品种穿透
          </button>
        </nav>
      </div>
    </header>
    <main class="app-main">
      <Dashboard v-if="activeTab === 'dashboard'" />
      <AnalyzeDashboard v-else-if="activeTab === 'analyze'" />
      <VarietyIntelligence v-else-if="activeTab === 'variety'" />
    </main>
    <footer class="app-footer">
      <p class="footer-text">© 2026 原料情报局 - 版权所有</p>
    </footer>
  </div>
</template>

<style scoped>
.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 100%);
  color: white;
  box-shadow: var(--shadow-md);
  position: sticky;
  top: 0;
  z-index: 100;
}

.app-header-content {
  max-width: var(--max-width);
  margin: 0 auto;
  padding: var(--spacing-md) var(--spacing-md);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-md);
}

.app-brand {
  text-align: center;
}

.app-title {
  font-size: var(--font-size-xl);
  font-weight: 700;
  margin-bottom: var(--spacing-xs);
}

.app-subtitle {
  font-size: var(--font-size-sm);
  opacity: 0.9;
  margin-bottom: 0;
}

.app-nav {
  display: flex;
  gap: var(--spacing-sm);
}

.nav-button {
  background: rgba(255, 255, 255, 0.2);
  color: white;
  padding: var(--spacing-sm) var(--spacing-lg);
  border-radius: var(--border-radius-full);
  font-size: var(--font-size-sm);
  font-weight: 500;
  transition: all var(--transition-normal);
}

.nav-button:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: translateY(-2px);
}

.nav-button.active {
  background: white;
  color: var(--primary-color);
  font-weight: 600;
}

.app-main {
  flex: 1;
  padding: var(--spacing-lg);
}

.app-footer {
  background-color: var(--bg-primary);
  border-top: 1px solid var(--border-color);
  padding: var(--spacing-md);
  text-align: center;
}

.footer-text {
  font-size: var(--font-size-sm);
  color: var(--text-light);
  margin-bottom: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .app-header-content {
    padding: var(--spacing-sm) var(--spacing-sm);
  }
  
  .app-title {
    font-size: var(--font-size-lg);
  }
  
  .app-main {
    padding: var(--spacing-md);
  }
  
  .nav-button {
    padding: var(--spacing-xs) var(--spacing-md);
    font-size: var(--font-size-xs);
  }
}

@media (max-width: 480px) {
  .app-nav {
    flex-direction: column;
    width: 100%;
  }
  
  .nav-button {
    width: 100%;
    text-align: center;
  }
}
</style>