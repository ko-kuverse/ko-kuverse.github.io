<template>
  <div class="alerts-page">
    <div class="page-header">
      <h2>预警管理</h2>
      <div class="header-actions">
        <el-button type="primary" @click="generateNewAlert">
          <el-icon><Plus /></el-icon> 模拟新预警
        </el-button>
        <el-button @click="refreshAlerts">
          <el-icon><Refresh /></el-icon> 刷新
        </el-button>
      </div>
    </div>

    <!-- 筛选栏 -->
    <el-card class="filter-card" shadow="hover">
      <div class="filter-row">
        <el-select v-model="filterLevel" placeholder="预警等级" clearable style="width: 120px">
          <el-option label="正常" value="info" />
          <el-option label="关注" value="attention" />
          <el-option label="预警" value="warning" />
          <el-option label="报警" value="danger" />
        </el-select>
        <el-select v-model="filterType" placeholder="预警类型" clearable style="width: 140px">
          <el-option label="冲击地压" value="冲击地压" />
          <el-option label="爆破作业" value="爆破作业" />
          <el-option label="机械振动" value="机械振动" />
          <el-option label="异常噪声" value="异常噪声" />
        </el-select>
        <el-select v-model="filterStatus" placeholder="处理状态" clearable style="width: 120px">
          <el-option label="未确认" value="unconfirmed" />
          <el-option label="已确认" value="confirmed" />
          <el-option label="已处置" value="resolved" />
        </el-select>
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          style="width: 240px"
        />
      </div>
    </el-card>

    <!-- 预警列表 -->
    <div class="alerts-grid">
      <el-card
        v-for="alert in filteredAlerts"
        :key="alert.id"
        class="alert-card"
        :class="alert.level"
        shadow="hover"
      >
        <div class="alert-header">
          <div class="alert-level-badge" :class="alert.level">
            {{ getLevelText(alert.level) }}
          </div>
          <div class="alert-time">{{ formatTime(alert.timestamp) }}</div>
        </div>
        
        <div class="alert-content">
          <div class="alert-type">{{ alert.type }}</div>
          <div class="alert-location">
            <el-icon><Location /></el-icon>
            {{ alert.location }}
          </div>
          <div class="alert-description">{{ alert.description }}</div>
        </div>
        
        <div class="alert-footer">
          <div class="alert-confidence">
            <span>置信度</span>
            <el-progress 
              :percentage="Math.round(alert.confidence * 100)" 
              :color="getConfidenceColor"
              :stroke-width="6"
            />
          </div>
          <div class="alert-actions">
            <el-button 
              v-if="alert.status === 'unconfirmed'"
              type="primary" 
              size="small"
              @click="confirmAlert(alert.id)"
            >
              确认
            </el-button>
            <el-button 
              v-if="alert.status !== 'resolved'"
              type="success" 
              size="small"
              @click="resolveAlert(alert.id)"
            >
              处置
            </el-button>
            <el-tag v-else type="success" size="small">已处置</el-tag>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 分页 -->
    <div class="pagination-wrapper">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="filteredAlerts.length"
        :page-sizes="[12, 24, 48]"
        layout="total, sizes, prev, pager, next"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAlertStore } from '@/stores/alert'

const alertStore = useAlertStore()

const filterLevel = ref('')
const filterType = ref('')
const filterStatus = ref('')
const dateRange = ref(null)
const currentPage = ref(1)
const pageSize = ref(12)

const filteredAlerts = computed(() => {
  let alerts = alertStore.activeAlerts
  
  if (filterLevel.value) {
    alerts = alerts.filter(a => a.level === filterLevel.value)
  }
  if (filterType.value) {
    alerts = alerts.filter(a => a.type === filterType.value)
  }
  if (filterStatus.value) {
    alerts = alerts.filter(a => a.status === filterStatus.value)
  }
  
  return alerts
})

const getLevelText = (level) => {
  const map = {
    'info': '正常',
    'attention': '关注',
    'warning': '预警',
    'danger': '报警'
  }
  return map[level] || level
}

const getConfidenceColor = (percentage) => {
  if (percentage < 60) return '#ff6d00'
  if (percentage < 80) return '#ffd600'
  return '#00c853'
}

const formatTime = (timestamp) => {
  const date = new Date(timestamp)
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const confirmAlert = (id) => {
  alertStore.confirmAlert(id)
}

const resolveAlert = (id) => {
  alertStore.resolveAlert(id)
}

const generateNewAlert = () => {
  alertStore.generateMockAlert()
}

const refreshAlerts = () => {
  // 刷新逻辑
}
</script>

<style scoped lang="scss">
.alerts-page {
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

.filter-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  margin-bottom: 20px;
}

.filter-row {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.alerts-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.alert-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  transition: all 0.3s;

  &.warning {
    border-left: 4px solid var(--danger);
  }

  &.danger {
    border-left: 4px solid var(--error);
  }

  &.info {
    border-left: 4px solid var(--accent-primary);
  }

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  }

  :deep(.el-card__body) {
    padding: 16px;
  }
}

.alert-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.alert-level-badge {
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;

  &.warning {
    background: rgba(255, 109, 0, 0.2);
    color: var(--danger);
  }

  &.danger {
    background: rgba(213, 0, 0, 0.2);
    color: var(--error);
  }

  &.info {
    background: rgba(0, 180, 216, 0.2);
    color: var(--accent-primary);
  }
}

.alert-time {
  font-size: 12px;
  color: var(--text-secondary);
}

.alert-content {
  margin-bottom: 16px;
}

.alert-type {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.alert-location {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.alert-description {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.alert-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
}

.alert-confidence {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;

  span {
    font-size: 12px;
    color: var(--text-secondary);
    white-space: nowrap;
  }

  :deep(.el-progress) {
    flex: 1;
  }
}

.alert-actions {
  display: flex;
  gap: 8px;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
}
</style>
