<script setup>
import { ref } from 'vue'

const props = defineProps({
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['search', 'selectHotword'])

const searchQuery = ref('')
const hotwords = ['司美格鲁肽', '富马酸伏诺拉生', '盐酸二甲双胍', '阿莫西林', '布洛芬']

const handleSearch = () => {
  if (searchQuery.value.trim()) {
    emit('search', searchQuery.value)
  }
}

const handleHotwordClick = (hotword) => {
  searchQuery.value = hotword
  emit('selectHotword', hotword)
  emit('search', hotword)
}

const handleKeyPress = (event) => {
  if (event.key === 'Enter') {
    handleSearch()
  }
}
</script>

<template>
  <div class="search-panel">
    <div class="search-input-wrapper">
      <input 
        v-model="searchQuery" 
        type="text" 
        placeholder="输入品种名或厂家名..."
        class="search-input"
        @keyup.enter="handleKeyPress"
      />
      <button 
        class="search-button" 
        @click="handleSearch"
        :disabled="loading || !searchQuery.trim()"
      >
        搜索
      </button>
    </div>
    
    <div class="hotwords-container">
      <span class="hotwords-label">热门搜索：</span>
      <div class="hotwords-list">
        <span 
          v-for="hotword in hotwords" 
          :key="hotword"
          class="hotword-chip"
          @click="handleHotwordClick(hotword)"
        >
          {{ hotword }}
        </span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.search-panel {
  width: 100%;
  max-width: 800px;
  margin: 0 auto;
}

.search-input-wrapper {
  display: flex;
  gap: var(--spacing-sm);
  margin-bottom: var(--spacing-md);
}

.search-input {
  flex: 1;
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

.search-button {
  background-color: var(--primary-color);
  color: white;
  padding: var(--spacing-md) var(--spacing-lg);
  border-radius: var(--border-radius-full);
  font-size: var(--font-size-md);
  font-weight: 500;
  transition: all var(--transition-normal);
}

.search-button:hover:not(:disabled) {
  background-color: var(--primary-dark);
  transform: translateY(-2px);
}

.search-button:disabled {
  background-color: var(--bg-tertiary);
  cursor: not-allowed;
}

.hotwords-container {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  flex-wrap: wrap;
}

.hotwords-label {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  font-weight: 500;
}

.hotwords-list {
  display: flex;
  gap: var(--spacing-xs);
  flex-wrap: wrap;
}

.hotword-chip {
  background-color: var(--bg-secondary);
  color: var(--text-secondary);
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--border-radius-full);
  font-size: var(--font-size-xs);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.hotword-chip:hover {
  background-color: var(--primary-light);
  color: white;
  transform: translateY(-1px);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .search-input-wrapper {
    flex-direction: column;
  }
  
  .hotwords-container {
    flex-direction: column;
    align-items: flex-start;
  }
  
  .hotwords-list {
    width: 100%;
  }
}
</style>