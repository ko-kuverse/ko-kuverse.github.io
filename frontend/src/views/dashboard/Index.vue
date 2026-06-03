<template>
  <div class="dashboard">
    <!-- 顶部统计卡片 -->
    <div class="stats-row">
      <el-card class="stat-card" shadow="hover">
        <div class="stat-content">
          <div class="stat-icon danger">
            <el-icon><Warning /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ alertStore.dangerCount }}</div>
            <div class="stat-label">危险预警</div>
          </div>
        </div>
      </el-card>
      
      <el-card class="stat-card" shadow="hover">
        <div class="stat-content">
          <div class="stat-icon warning">
            <el-icon><Bell /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ alertStore.warningCount }}</div>
            <div class="stat-label">一般预警</div>
          </div>
        </div>
      </el-card>
      
      <el-card class="stat-card" shadow="hover">
        <div class="stat-content">
          <div class="stat-icon info">
            <el-icon><Phone /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ dasStore.stats.maxAmplitude.toFixed(2) }}</div>
            <div class="stat-label">最大振幅 (nm/m/s)</div>
          </div>
        </div>
      </el-card>
      
      <el-card class="stat-card" shadow="hover">
        <div class="stat-content">
          <div class="stat-icon success">
            <el-icon><CircleCheck /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ dasStore.stats.eventCount }}</div>
            <div class="stat-label">今日事件</div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 主要内容区 -->
    <div class="main-grid">
      <!-- 左侧：3D场景 -->
      <el-card class="scene-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>矿井3D全景</span>
            <el-button type="primary" size="small" @click="resetView">
              <el-icon><Refresh /></el-icon> 重置视角
            </el-button>
          </div>
        </template>
        <div class="scene-container" ref="sceneContainer">
          <MineScene />
        </div>
      </el-card>

      <!-- 右侧：DAS实时数据面板 -->
      <el-card class="das-panel-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>DAS声波监测 - 瀑布图</span>
            <div class="header-actions">
              <el-tag size="small" :type="streamTagType">{{ streamStatusText }}</el-tag>
              <span v-if="dasStore.latestFrame" class="frame-time">
                {{ dasStore.latestFrame.timestampUtc }}
              </span>
              <el-button type="text" @click="$router.push('/monitoring/das')">
                详情 <el-icon><ArrowRight /></el-icon>
              </el-button>
            </div>
          </div>
        </template>
        <WaterfallPlot :data="dasStore.waterfallData" height="560px" />
      </el-card>
    </div>

    <!-- 底部：风险仪表盘 -->
    <el-card class="risk-dashboard" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>综合风险评估</span>
          <el-button type="primary" size="small" @click="refreshRisk">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
        </div>
      </template>
      <div class="risk-content">
        <div class="risk-gauge">
          <div class="gauge-container">
            <div class="gauge-value" :style="{ color: riskColor }">{{ riskLevel }}%</div>
            <div class="gauge-label">综合风险指数</div>
            <div class="gauge-bar">
              <div class="gauge-progress" :style="{ width: riskLevel + '%', background: riskGradient }"></div>
            </div>
          </div>
        </div>
        <div class="risk-distribution">
          <div class="dist-item">
            <div class="dist-dot normal"></div>
            <span class="dist-label">正常</span>
            <span class="dist-value">42</span>
          </div>
          <div class="dist-item">
            <div class="dist-dot attention"></div>
            <span class="dist-label">关注</span>
            <span class="dist-value">8</span>
          </div>
          <div class="dist-item">
            <div class="dist-dot warning"></div>
            <span class="dist-label">预警</span>
            <span class="dist-value">3</span>
          </div>
          <div class="dist-item">
            <div class="dist-dot danger"></div>
            <span class="dist-label">报警</span>
            <span class="dist-value">1</span>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useAlertStore } from '@/stores/alert'
import { useDasStore } from '@/stores/das'
import WaterfallPlot from '@/components/charts/WaterfallPlot.vue'
import MineScene from '@/components/three/MineScene.vue'

const alertStore = useAlertStore()
const dasStore = useDasStore()

const sceneContainer = ref(null)
const riskLevel = ref(35)

// 计算风险颜色
const riskColor = computed(() => {
  if (riskLevel.value < 25) return '#00c853'
  if (riskLevel.value < 50) return '#ffd600'
  if (riskLevel.value < 75) return '#ff6d00'
  return '#d50000'
})

const riskGradient = computed(() => {
  return `linear-gradient(90deg, #00c853 0%, #ffd600 33%, #ff6d00 66%, #d50000 100%)`
})

const streamTagType = computed(() => {
  const map = {
    connected: 'success',
    connecting: 'warning',
    error: 'danger',
    disconnected: 'info',
    idle: 'info'
  }
  return map[dasStore.connectionStatus] || 'info'
})

const streamStatusText = computed(() => {
  const map = {
    connected: '实时流',
    connecting: '连接中',
    error: '模拟数据',
    disconnected: '已断开',
    idle: '待连接'
  }
  return map[dasStore.connectionStatus] || dasStore.connectionStatus
})

const refreshRisk = () => {
  riskLevel.value = Math.floor(Math.random() * 60) + 20
}

const resetView = () => {
  // 触发3D场景重置
}

let updateTimer = null

onMounted(() => {
  dasStore.resetStreamData()
  dasStore.connectStream().catch(() => {
    dasStore.initData()
    updateTimer = setInterval(() => {
      dasStore.updateRealtimeData()
    }, 1000)
  })
})

onUnmounted(() => {
  if (updateTimer) clearInterval(updateTimer)
})
</script>

<style scoped lang="scss">
.dashboard {
  padding: 0;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.stat-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);

  :deep(.el-card__body) {
    padding: 16px;
  }
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;

  &.danger {
    background: rgba(213, 0, 0, 0.2);
    color: var(--error);
  }

  &.warning {
    background: rgba(255, 214, 0, 0.2);
    color: var(--warning);
  }

  &.info {
    background: rgba(0, 180, 216, 0.2);
    color: var(--accent-primary);
  }

  &.success {
    background: rgba(0, 200, 83, 0.2);
    color: var(--success);
  }
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.2;
}

.stat-label {
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 4px;
}

.main-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 20px;
}

.scene-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);

  :deep(.el-card__body) {
    padding: 0;
    height: 600px;
  }
}

.scene-container {
  width: 100%;
  height: 100%;
}

.das-panel-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);

  :deep(.el-card__body) {
    padding: 12px;
    height: 600px;
  }
}

.frame-time {
  max-width: 220px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 12px;
  color: var(--text-secondary);
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-weight: 600;
  color: var(--text-primary);
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.risk-dashboard {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
}

.risk-content {
  display: flex;
  align-items: center;
  gap: 60px;
  padding: 20px;
}

.risk-gauge {
  flex: 1;
}

.gauge-container {
  text-align: center;
}

.gauge-value {
  font-size: 64px;
  font-weight: 700;
  line-height: 1;
  margin-bottom: 8px;
}

.gauge-label {
  font-size: 16px;
  color: var(--text-secondary);
  margin-bottom: 20px;
}

.gauge-bar {
  width: 100%;
  height: 12px;
  background: var(--bg-secondary);
  border-radius: 6px;
  overflow: hidden;
}

.gauge-progress {
  height: 100%;
  border-radius: 6px;
  transition: width 0.5s ease;
}

.risk-distribution {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  min-width: 300px;
}

.dist-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: var(--bg-secondary);
  border-radius: 8px;
}

.dist-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;

  &.normal {
    background: var(--success);
    box-shadow: 0 0 8px var(--success);
  }

  &.attention {
    background: var(--warning);
    box-shadow: 0 0 8px var(--warning);
  }

  &.warning {
    background: var(--danger);
    box-shadow: 0 0 8px var(--danger);
  }

  &.danger {
    background: var(--error);
    box-shadow: 0 0 8px var(--error);
  }
}

.dist-label {
  flex: 1;
  color: var(--text-secondary);
}

.dist-value {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
}
</style>
