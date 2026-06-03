<template>
  <div class="settings-page">
    <div class="page-header">
      <h2>系统设置</h2>
    </div>

    <el-tabs v-model="activeTab" type="border-card" class="settings-tabs">
      <!-- 阈值配置 -->
      <el-tab-pane label="阈值配置" name="thresholds">
        <div class="threshold-section">
          <h3>DAS声波监测阈值</h3>
          <el-form :model="dasThresholds" label-width="180px">
            <el-form-item label="预警触发阈值">
              <el-slider v-model="dasThresholds.warning" :max="100" show-input />
            </el-form-item>
            <el-form-item label="报警触发阈值">
              <el-slider v-model="dasThresholds.danger" :max="100" show-input />
            </el-form-item>
            <el-form-item label="STA窗口 (s)">
              <el-input-number v-model="dasThresholds.staWindow" :min="0.1" :max="2" :step="0.1" />
            </el-form-item>
            <el-form-item label="LTA窗口 (s)">
              <el-input-number v-model="dasThresholds.ltaWindow" :min="1" :max="10" :step="0.5" />
            </el-form-item>
          </el-form>

          <div class="form-actions">
            <el-button type="primary" @click="saveThresholds">保存配置</el-button>
            <el-button @click="resetThresholds">重置默认</el-button>
          </div>
        </div>
      </el-tab-pane>

      <!-- 系统信息 -->
      <el-tab-pane label="系统信息" name="system">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="系统名称">一纤感知，全域预警</el-descriptions-item>
          <el-descriptions-item label="系统版本">v1.0.0</el-descriptions-item>
          <el-descriptions-item label="前端版本">Vue 3.4 + Element Plus</el-descriptions-item>
          <el-descriptions-item label="后端版本">Flask 3.0</el-descriptions-item>
          <el-descriptions-item label="数据库">PostgreSQL 15 + InfluxDB 2.7</el-descriptions-item>
          <el-descriptions-item label="缓存">Redis 7.0</el-descriptions-item>
          <el-descriptions-item label="部署时间">2024-06-02</el-descriptions-item>
          <el-descriptions-item label="运行时长">15天 8小时</el-descriptions-item>
        </el-descriptions>

        <div class="system-stats">
          <h3>系统资源</h3>
          <div class="stats-grid">
            <el-card class="stat-card" shadow="hover">
              <div class="stat-title">CPU使用率</div>
              <el-progress :percentage="35" :color="getResourceColor" />
            </el-card>
            <el-card class="stat-card" shadow="hover">
              <div class="stat-title">内存使用率</div>
              <el-progress :percentage="62" :color="getResourceColor" />
            </el-card>
            <el-card class="stat-card" shadow="hover">
              <div class="stat-title">磁盘使用率</div>
              <el-progress :percentage="48" :color="getResourceColor" />
            </el-card>
            <el-card class="stat-card" shadow="hover">
              <div class="stat-title">网络延迟</div>
              <div class="network-latency">12ms</div>
            </el-card>
          </div>
        </div>
      </el-tab-pane>

      <!-- 操作日志 -->
      <el-tab-pane label="操作日志" name="logs">
        <div class="logs-header">
          <el-input v-model="logSearch" placeholder="搜索日志" style="width: 300px">
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          <el-button type="primary" @click="exportLogs">导出日志</el-button>
        </div>
        <el-timeline class="logs-timeline">
          <el-timeline-item
            v-for="log in logs"
            :key="log.id"
            :type="log.type"
            :timestamp="log.time"
          >
            <div class="log-content">
              <div class="log-title">{{ log.title }}</div>
              <div class="log-desc">{{ log.description }}</div>
              <div class="log-user">操作人: {{ log.user }}</div>
            </div>
          </el-timeline-item>
        </el-timeline>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const activeTab = ref('thresholds')
const logSearch = ref('')

const dasThresholds = ref({
  warning: 30,
  danger: 60,
  staWindow: 0.2,
  ltaWindow: 2.0
})

const logs = ref([
  { id: 1, type: 'primary', time: '2024-06-02 14:30:00', title: '系统登录', description: '用户 管理员 登录系统', user: '管理员' },
  { id: 2, type: 'warning', time: '2024-06-02 14:25:00', title: '阈值修改', description: '修改了DAS预警阈值配置', user: '安全工程师' },
  { id: 3, type: 'success', time: '2024-06-02 14:20:00', title: '预警确认', description: '确认了冲击地压预警', user: '监控值班员' },
  { id: 4, type: 'danger', time: '2024-06-02 14:15:00', title: '预警生成', description: '系统生成冲击地压预警', user: '系统' },
  { id: 5, type: 'primary', time: '2024-06-02 14:00:00', title: '数据导出', description: '导出了DAS历史数据', user: '科研人员' }
])

const getResourceColor = (percentage) => {
  if (percentage < 50) return '#00c853'
  if (percentage < 80) return '#ffd600'
  return '#d50000'
}

const saveThresholds = () => {
  console.log('保存阈值配置')
}

const resetThresholds = () => {
  console.log('重置默认阈值')
}

const exportLogs = () => {
  console.log('导出日志')
}
</script>

<style scoped lang="scss">
.settings-page {
  padding: 0;
}

.page-header {
  margin-bottom: 20px;

  h2 {
    margin: 0;
    color: var(--text-primary);
  }
}

.settings-tabs {
  background: var(--bg-card);
  border: 1px solid var(--border-color);

  :deep(.el-tabs__header) {
    background: var(--bg-secondary);
    border-bottom: 1px solid var(--border-color);
  }

  :deep(.el-tabs__item) {
    color: var(--text-secondary);

    &.is-active {
      color: var(--accent-primary);
    }
  }

  :deep(.el-tabs__content) {
    padding: 20px;
  }
}

.threshold-section {
  h3 {
    color: var(--text-primary);
    margin: 0 0 20px 0;
  }
}

.form-actions {
  display: flex;
  gap: 12px;
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid var(--border-color);
}

.system-stats {
  margin-top: 30px;

  h3 {
    color: var(--text-primary);
    margin: 0 0 20px 0;
  }
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.stat-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);

  :deep(.el-card__body) {
    padding: 16px;
  }
}

.stat-title {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.network-latency {
  font-size: 24px;
  font-weight: 600;
  color: var(--success);
}

.logs-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 20px;
}

.logs-timeline {
  padding: 20px;
}

.log-content {
  .log-title {
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 4px;
  }

  .log-desc {
    font-size: 13px;
    color: var(--text-secondary);
    margin-bottom: 4px;
  }

  .log-user {
    font-size: 12px;
    color: var(--text-secondary);
  }
}
</style>
