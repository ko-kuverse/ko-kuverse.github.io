<template>
  <div class="das-detail">
    <div class="detail-header">
      <h2>DAS声波监测详情</h2>
      <div class="header-actions">
        <el-button-group>
          <el-button type="primary" :plain="viewMode !== 'waterfall'" @click="viewMode = 'waterfall'">
            瀑布图
          </el-button>
          <el-button type="primary" :plain="viewMode !== 'proxy'" @click="viewMode = 'proxy'">
            代理迹
          </el-button>
          <el-button type="primary" :plain="viewMode !== 'events'" @click="viewMode = 'events'">
            事件检测
          </el-button>
        </el-button-group>
        <el-button type="success" @click="refreshData">
          <el-icon><Refresh /></el-icon> 刷新数据
        </el-button>
      </div>
    </div>

    <el-card class="stream-card" shadow="hover">
      <div class="stream-controls">
        <div class="stream-status">
          <el-tag :type="streamTagType">{{ streamStatusText }}</el-tag>
          <span v-if="dasStore.latestFrame" class="stream-meta">
            {{ dasStore.latestFrame.fileName }} · {{ dasStore.latestFrame.timestampUtc }}
          </span>
          <span v-else class="stream-meta">{{ dasStore.streamUrl }}</span>
        </div>
        <el-input v-model="dasStore.streamUrl" class="stream-url" size="small" />
        <el-button-group>
          <el-button size="small" type="primary" :loading="dasStore.connectionStatus === 'connecting'" @click="connectRealtime">
            连接实时模拟
          </el-button>
          <el-button size="small" @click="dasStore.disconnectStream">
            断开
          </el-button>
          <el-button size="small" @click="resetToMock">
            使用模拟数据
          </el-button>
        </el-button-group>
      </div>
      <div v-if="dasStore.streamError" class="stream-error">{{ dasStore.streamError }}</div>
    </el-card>

    <!-- 参数信息 -->
    <el-card class="params-card" shadow="hover">
      <div class="params-grid">
        <div class="param-item">
          <span class="param-label">通道数</span>
          <span class="param-value">{{ dasStore.channels }}</span>
        </div>
        <div class="param-item">
          <span class="param-label">采样率</span>
          <span class="param-value">{{ dasStore.samplingRate }} Hz</span>
        </div>
        <div class="param-item">
          <span class="param-label">标距</span>
          <span class="param-value">{{ dasStore.gaugeLength }} m</span>
        </div>
        <div class="param-item">
          <span class="param-label">道间距</span>
          <span class="param-value">{{ dasStore.channelSpacing }} m</span>
        </div>
        <div class="param-item">
          <span class="param-label">最大振幅</span>
          <span class="param-value highlight">{{ dasStore.stats.maxAmplitude.toFixed(2) }} nm/m/s</span>
        </div>
        <div class="param-item">
          <span class="param-label">平均振幅</span>
          <span class="param-value">{{ dasStore.stats.avgAmplitude.toFixed(2) }} nm/m/s</span>
        </div>
      </div>
    </el-card>

    <!-- 瀑布图视图 -->
    <el-card v-if="viewMode === 'waterfall'" class="chart-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>瀑布图 (Waterfall Plot)</span>
          <div class="chart-controls">
            <el-slider v-model="colorRange" range :max="20" class="range-slider" />
            <span class="range-label">色彩范围</span>
          </div>
        </div>
      </template>
      <WaterfallPlot :data="dasStore.waterfallData" :max-value="colorRange[1]" height="500px" />
    </el-card>

    <!-- 代理迹视图 -->
    <el-card v-if="viewMode === 'proxy'" class="chart-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>DAS代理迹 (Proxy Trace)</span>
          <div class="chart-controls">
            <el-select v-model="selectedChannel" placeholder="选择通道" style="width: 120px">
              <el-option v-for="i in 52" :key="i" :label="`通道 ${i}`" :value="i" />
            </el-select>
          </div>
        </div>
      </template>
      <ProxyTraceChart :data="dasStore.proxyTrace" height="500px" />
    </el-card>

    <!-- 事件检测视图 -->
    <el-card v-if="viewMode === 'events'" class="chart-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>事件检测 (STA/LTA)</span>
          <div class="chart-controls">
            <el-form :inline="true" size="small">
              <el-form-item label="STA窗口">
                <el-input-number v-model="staWindow" :min="0.1" :max="1" :step="0.1" />
              </el-form-item>
              <el-form-item label="LTA窗口">
                <el-input-number v-model="ltaWindow" :min="1" :max="5" :step="0.5" />
              </el-form-item>
              <el-form-item label="触发阈值">
                <el-input-number v-model="triggerThreshold" :min="1" :max="5" :step="0.5" />
              </el-form-item>
            </el-form>
          </div>
        </div>
      </template>
      <div class="events-content">
        <ProxyTraceChart :data="dasStore.proxyTrace" :events="dasStore.detectedEvents" height="350px" />
        <el-table :data="dasStore.detectedEvents" class="events-table" size="small">
          <el-table-column prop="time" label="时间 (s)" width="100" />
          <el-table-column prop="channel" label="通道" width="80" />
          <el-table-column prop="type" label="类型" width="100">
            <template #default="{ row }">
              <el-tag :type="getEventTypeTag(row.type)" size="small">{{ row.type }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="amplitude" label="振幅" width="100">
            <template #default="{ row }">
              {{ row.amplitude.toFixed(2) }}
            </template>
          </el-table-column>
          <el-table-column prop="confidence" label="置信度" width="100">
            <template #default="{ row }">
              <el-progress :percentage="Math.round(row.confidence * 100)" :color="getConfidenceColor" />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="100">
            <template #default="{ row }">
              <el-button type="primary" size="small" @click="viewEventDetail(row)">详情</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useDasStore } from '@/stores/das'
import WaterfallPlot from '@/components/charts/WaterfallPlot.vue'
import ProxyTraceChart from '@/components/charts/ProxyTraceChart.vue'

const dasStore = useDasStore()

const viewMode = ref('waterfall')
const colorRange = ref([0, 10])
const selectedChannel = ref(25)
const staWindow = ref(0.2)
const ltaWindow = ref(2.0)
const triggerThreshold = ref(3.0)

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
    connected: '实时流已连接',
    connecting: '实时流连接中',
    error: '实时流异常',
    disconnected: '实时流已断开',
    idle: '实时流未连接'
  }
  return map[dasStore.connectionStatus] || dasStore.connectionStatus
})

const connectRealtime = () => {
  dasStore.resetStreamData()
  dasStore.connectStream().catch(() => {
    dasStore.initData()
  })
}

const resetToMock = () => {
  dasStore.disconnectStream()
  dasStore.resetStreamData()
  dasStore.initData()
}

const refreshData = () => {
  if (dasStore.isStreamConnected) return
  dasStore.initData()
}

const getEventTypeTag = (type) => {
  const map = {
    '微震': 'primary',
    '爆破': 'danger',
    '机械振动': 'warning'
  }
  return map[type] || 'info'
}

const getConfidenceColor = (percentage) => {
  if (percentage < 60) return '#ff6d00'
  if (percentage < 80) return '#ffd600'
  return '#00c853'
}

const viewEventDetail = (event) => {
  console.log('View event detail:', event)
}
</script>

<style scoped lang="scss">
.das-detail {
  padding: 0;
}

.detail-header {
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

.stream-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  margin-bottom: 20px;

  :deep(.el-card__body) {
    padding: 14px 16px;
  }
}

.stream-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.stream-status {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 300px;
}

.stream-meta {
  max-width: 360px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 12px;
  color: var(--text-secondary);
}

.stream-url {
  flex: 1;
}

.stream-error {
  margin-top: 10px;
  color: var(--error);
  font-size: 12px;
}

.params-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  margin-bottom: 20px;
}

.params-grid {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 20px;
}

.param-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.param-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.param-value {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);

  &.highlight {
    color: var(--accent-primary);
  }
}

.chart-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);

  :deep(.el-card__body) {
    padding: 12px;
  }
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.chart-controls {
  display: flex;
  align-items: center;
  gap: 16px;
}

.range-slider {
  width: 200px;
}

.range-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.events-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.events-table {
  background: transparent;
}
</style>
