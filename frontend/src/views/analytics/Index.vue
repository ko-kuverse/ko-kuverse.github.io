<template>
  <div class="analytics-page">
    <div class="page-header">
      <h2>数据分析</h2>
      <div class="header-actions">
        <el-button type="primary" @click="runAnalysis">
          <el-icon><VideoPlay /></el-icon> 运行分析
        </el-button>
        <el-button @click="exportData">
          <el-icon><Download /></el-icon> 导出数据
        </el-button>
      </div>
    </div>

    <!-- 预处理管线 -->
    <el-card class="pipeline-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>数据处理管线</span>
          <el-tag v-if="isProcessing" type="warning" effect="dark">
            <el-icon class="is-loading"><Loading /></el-icon> 处理中...
          </el-tag>
          <el-tag v-else type="success">就绪</el-tag>
        </div>
      </template>
      
      <div class="pipeline-steps">
        <div 
          v-for="(step, index) in pipelineSteps" 
          :key="step.id"
          class="pipeline-step"
          :class="{ active: currentStep >= index, completed: currentStep > index }"
        >
          <div class="step-icon">
            <el-icon v-if="currentStep > index"><Check /></el-icon>
            <el-icon v-else-if="currentStep === index" class="is-loading"><Loading /></el-icon>
            <span v-else>{{ index + 1 }}</span>
          </div>
          <div class="step-content">
            <div class="step-name">{{ step.name }}</div>
            <div class="step-desc">{{ step.description }}</div>
          </div>
          <div v-if="index < pipelineSteps.length - 1" class="step-arrow">
            <el-icon><ArrowRight /></el-icon>
          </div>
        </div>
      </div>

      <!-- 处理进度 -->
      <div v-if="isProcessing" class="progress-section">
        <el-progress 
          :percentage="processingProgress" 
          :stroke-width="8"
          :color="progressColors"
        />
        <div class="progress-info">
          <span>{{ processingStatus }}</span>
          <span>{{ processingProgress }}%</span>
        </div>
      </div>
    </el-card>

    <!-- 分析结果 -->
    <div class="analysis-grid">
      <!-- 频谱分析 -->
      <el-card class="analysis-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>频谱分析</span>
            <el-button type="text" size="small">查看详情</el-button>
          </div>
        </template>
        <div ref="spectrumRef" class="spectrum-container"></div>
      </el-card>

      <!-- 事件统计 -->
      <el-card class="analysis-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>事件统计</span>
            <el-radio-group v-model="timeRange" size="small">
              <el-radio-button label="day">今日</el-radio-button>
              <el-radio-button label="week">本周</el-radio-button>
              <el-radio-button label="month">本月</el-radio-button>
            </el-radio-group>
          </div>
        </template>
        <div class="stats-list">
          <div class="stat-row">
            <span class="stat-name">微震事件</span>
            <span class="stat-value">{{ eventStats.microseismic }}</span>
          </div>
          <div class="stat-row">
            <span class="stat-name">爆破作业</span>
            <span class="stat-value">{{ eventStats.blasting }}</span>
          </div>
          <div class="stat-row">
            <span class="stat-name">机械振动</span>
            <span class="stat-value">{{ eventStats.mechanical }}</span>
          </div>
          <div class="stat-row">
            <span class="stat-name">异常噪声</span>
            <span class="stat-value">{{ eventStats.noise }}</span>
          </div>
        </div>
      </el-card>

      <!-- 交叉验证 -->
      <el-card class="analysis-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>DAS × 地震仪 交叉验证</span>
            <el-tag type="success" size="small">匹配率 87%</el-tag>
          </div>
        </template>
        <div class="validation-content">
          <div class="validation-chart">
            <div class="chart-placeholder">
              <el-icon><DataAnalysis /></el-icon>
              <span>三面板对比视图</span>
            </div>
          </div>
          <div class="validation-stats">
            <div class="val-stat">
              <span class="val-label">共同事件</span>
              <span class="val-value">24</span>
            </div>
            <div class="val-stat">
              <span class="val-label">仅DAS检测</span>
              <span class="val-value">5</span>
            </div>
            <div class="val-stat">
              <span class="val-label">仅地震仪</span>
              <span class="val-value">3</span>
            </div>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const isProcessing = ref(false)
const currentStep = ref(-1)
const processingProgress = ref(0)
const processingStatus = ref('')
const timeRange = ref('day')

const pipelineSteps = [
  { id: 1, name: '数据读取', description: '从HDF5/SEG-Y读取原始数据' },
  { id: 2, name: '去趋势', description: '消除线性趋势和直流偏移' },
  { id: 3, name: '带通滤波', description: '2-20Hz带通滤波' },
  { id: 4, name: '共模噪声去除', description: '中值参考消除共模噪声' },
  { id: 5, name: '事件检测', description: 'STA/LTA触发检测' },
  { id: 6, name: '特征提取', description: '时频特征计算' }
]

const progressColors = [
  { color: '#00b4d8', percentage: 20 },
  { color: '#00c853', percentage: 40 },
  { color: '#ffd600', percentage: 60 },
  { color: '#ff6d00', percentage: 80 },
  { color: '#00c853', percentage: 100 }
]

const eventStats = ref({
  microseismic: 12,
  blasting: 5,
  mechanical: 8,
  noise: 3
})

const runAnalysis = async () => {
  isProcessing.value = true
  currentStep.value = 0
  processingProgress.value = 0
  
  for (let i = 0; i < pipelineSteps.length; i++) {
    currentStep.value = i
    processingStatus.value = `正在执行: ${pipelineSteps[i].name}`
    
    // 模拟处理进度
    for (let p = 0; p <= 100; p += 10) {
      processingProgress.value = Math.round((i * 100 + p) / pipelineSteps.length)
      await new Promise(resolve => setTimeout(resolve, 100))
    }
  }
  
  currentStep.value = pipelineSteps.length
  processingStatus.value = '处理完成'
  isProcessing.value = false
}

const exportData = () => {
  console.log('Export data')
}

onMounted(() => {
  // 初始化
})
</script>

<style scoped lang="scss">
.analytics-page {
  padding: 0;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;

  h2 {
    margin: 0;
    color: var(--text-primary);
  }
}

.header-actions {
  display: flex;
  gap: 12px;
}

.pipeline-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.pipeline-steps {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 0;
}

.pipeline-step {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
  opacity: 0.5;
  transition: all 0.3s;

  &.active {
    opacity: 1;
  }

  &.completed {
    opacity: 1;

    .step-icon {
      background: var(--success);
    }
  }

  &.active .step-icon {
    background: var(--accent-primary);
    animation: pulse 1.5s infinite;
  }
}

@keyframes pulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(0, 180, 216, 0.4); }
  50% { box-shadow: 0 0 0 10px rgba(0, 180, 216, 0); }
}

.step-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: var(--bg-secondary);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  color: var(--text-primary);
}

.step-content {
  flex: 1;
}

.step-name {
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.step-desc {
  font-size: 12px;
  color: var(--text-secondary);
}

.step-arrow {
  padding: 0 16px;
  color: var(--text-secondary);
}

.progress-section {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid var(--border-color);
}

.progress-info {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
  font-size: 13px;
  color: var(--text-secondary);
}

.analysis-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.analysis-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);

  :deep(.el-card__body) {
    padding: 16px;
  }
}

.spectrum-container {
  height: 250px;
  background: var(--bg-secondary);
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
}

.stats-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.stat-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px;
  background: var(--bg-secondary);
  border-radius: 8px;
}

.stat-name {
  color: var(--text-secondary);
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
}

.validation-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.validation-chart {
  height: 180px;
  background: var(--bg-secondary);
  border-radius: 4px;
}

.chart-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  gap: 8px;

  .el-icon {
    font-size: 32px;
  }
}

.validation-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.val-stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 12px;
  background: var(--bg-secondary);
  border-radius: 8px;
}

.val-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.val-value {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
}
</style>
