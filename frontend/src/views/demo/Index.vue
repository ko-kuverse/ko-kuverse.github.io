<template>
  <div class="demo-page">
    <div class="page-header">
      <h2>演示模式</h2>
      <p class="subtitle">"一纤感知，全域预警"矿井灾害监测系统演示</p>
    </div>

    <!-- 场景选择 -->
    <div class="scene-selection">
      <el-card 
        v-for="scene in scenes" 
        :key="scene.id"
        class="scene-card"
        :class="{ active: selectedScene === scene.id }"
        shadow="hover"
        @click="selectScene(scene.id)"
      >
        <div class="scene-icon">
          <el-icon :size="48">
            <component :is="scene.icon" />
          </el-icon>
        </div>
        <div class="scene-name">{{ scene.name }}</div>
        <div class="scene-desc">{{ scene.description }}</div>
      </el-card>
    </div>

    <!-- 演示内容 -->
    <el-card class="demo-content" shadow="hover">
      <template #header>
        <div class="content-header">
          <span>{{ currentScene?.name }}</span>
          <el-button-group>
            <el-button type="primary" size="small" @click="startDemo">
              <el-icon><VideoPlay /></el-icon> 开始演示
            </el-button>
            <el-button size="small" @click="resetDemo">
              <el-icon><Refresh /></el-icon> 重置
            </el-button>
          </el-button-group>
        </div>
      </template>

      <div class="demo-stage">
        <!-- 演示步骤指示器 -->
        <div class="step-indicator">
          <div 
            v-for="(step, index) in demoSteps" 
            :key="index"
            class="step-dot"
            :class="{ active: currentStep >= index, completed: currentStep > index }"
          >
            <span>{{ index + 1 }}</span>
          </div>
        </div>

        <!-- 演示主区域 -->
        <div class="demo-main">
          <div v-if="isPlaying" class="playing-content">
            <div class="demo-visual">
              <MineScene v-if="selectedScene === 'overview'" />
              <WaterfallPlot v-if="selectedScene === 'das'" :data="demoWaterfallData" height="400px" />
            </div>
            <div class="demo-info">
              <h3>{{ demoSteps[currentStep]?.title }}</h3>
              <p>{{ demoSteps[currentStep]?.description }}</p>
              <div class="demo-stats" v-if="demoSteps[currentStep]?.stats">
                <div 
                  v-for="(stat, key) in demoSteps[currentStep].stats" 
                  :key="key"
                  class="demo-stat"
                >
                  <span class="stat-label">{{ key }}</span>
                  <span class="stat-value">{{ stat }}</span>
                </div>
              </div>
            </div>
          </div>
          <div v-else class="ready-content">
            <el-icon :size="64"><VideoPlay /></el-icon>
            <p>点击"开始演示"查看{{ currentScene?.name }}演示</p>
          </div>
        </div>

        <!-- 演示控制 -->
        <div class="demo-controls">
          <el-button :disabled="currentStep === 0" @click="prevStep">
            <el-icon><ArrowLeft /></el-icon> 上一步
          </el-button>
          <el-progress :percentage="stepProgress" :show-text="false" class="step-progress" />
          <el-button :disabled="currentStep >= demoSteps.length - 1" @click="nextStep">
            下一步 <el-icon><ArrowRight /></el-icon>
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 典型案例 -->
    <el-card class="cases-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>典型案例</span>
          <el-button type="text">查看全部</el-button>
        </div>
      </template>
      <div class="cases-grid">
        <div v-for="case_ in cases" :key="case_.id" class="case-item">
          <div class="case-image">
            <el-icon :size="32"><Document /></el-icon>
          </div>
          <div class="case-info">
            <div class="case-title">{{ case_.title }}</div>
            <div class="case-date">{{ case_.date }}</div>
          </div>
          <el-button type="primary" size="small">查看</el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import MineScene from '@/components/three/MineScene.vue'
import WaterfallPlot from '@/components/charts/WaterfallPlot.vue'

const selectedScene = ref('overview')
const currentStep = ref(0)
const isPlaying = ref(false)

const scenes = [
  { 
    id: 'overview', 
    name: '系统总览', 
    description: '展示系统整体架构和监测能力',
    icon: 'Monitor'
  },
  { 
    id: 'das', 
    name: 'DAS声波监测', 
    description: '演示声波事件检测和定位',
    icon: 'Phone'
  }
]

const currentScene = computed(() => scenes.find(s => s.id === selectedScene.value))

const demoSteps = [
  { title: '数据采集', description: '光纤传感器实时采集井下数据', stats: { '采样率': '500Hz', '通道数': '52' } },
  { title: '信号处理', description: '对原始数据进行预处理和特征提取', stats: { '滤波频段': '2-20Hz', '信噪比': '28dB' } },
  { title: '事件检测', description: 'AI算法自动识别异常事件', stats: { '检测延迟': '<1s', '准确率': '92%' } },
  { title: '风险预警', description: '综合评估风险等级并发出预警', stats: { '预警等级': '二级', '响应时间': '3s' } }
]

const stepProgress = computed(() => ((currentStep.value + 1) / demoSteps.length) * 100)

// 模拟数据
const demoWaterfallData = ref([])

const cases = [
  { id: 1, title: '2024年3月冲击地压预警案例', date: '2024-03-15' },
  { id: 2, title: '2024年2月爆破振动识别案例', date: '2024-02-28' },
  { id: 3, title: '2024年1月机械振动定位案例', date: '2024-01-20' },
  { id: 4, title: 'DAS代理迹事件检测典型案例', date: '2023-12-10' }
]

const generateDemoData = () => {
  // 瀑布图数据
  const wf = []
  for (let t = 0; t < 100; t++) {
    const row = []
    for (let ch = 0; ch < 52; ch++) {
      let v = (Math.random() - 0.5) * 2
      if (t > 40 && t < 60 && ch > 20 && ch < 35) v += 5
      row.push(v)
    }
    wf.push(row)
  }
  demoWaterfallData.value = wf
}

const selectScene = (id) => {
  selectedScene.value = id
  resetDemo()
}

const startDemo = () => {
  isPlaying.value = true
  currentStep.value = 0
}

const resetDemo = () => {
  isPlaying.value = false
  currentStep.value = 0
}

const nextStep = () => {
  if (currentStep.value < demoSteps.length - 1) {
    currentStep.value++
  }
}

const prevStep = () => {
  if (currentStep.value > 0) {
    currentStep.value--
  }
}

onMounted(() => {
  generateDemoData()
})
</script>

<style scoped lang="scss">
.demo-page {
  padding: 0;
}

.page-header {
  text-align: center;
  margin-bottom: 30px;

  h2 {
    margin: 0 0 8px 0;
    color: var(--text-primary);
  }

  .subtitle {
    color: var(--text-secondary);
    margin: 0;
  }
}

.scene-selection {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 20px;
}

.scene-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  cursor: pointer;
  transition: all 0.3s;
  text-align: center;

  &.active {
    border-color: var(--accent-primary);
    background: rgba(0, 180, 216, 0.1);
  }

  &:hover {
    transform: translateY(-2px);
  }

  :deep(.el-card__body) {
    padding: 24px;
  }
}

.scene-icon {
  color: var(--accent-primary);
  margin-bottom: 12px;
}

.scene-name {
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.scene-desc {
  font-size: 12px;
  color: var(--text-secondary);
}

.demo-content {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  margin-bottom: 20px;
}

.content-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.demo-stage {
  padding: 20px 0;
}

.step-indicator {
  display: flex;
  justify-content: center;
  gap: 40px;
  margin-bottom: 30px;
}

.step-dot {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--bg-secondary);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  font-weight: 600;
  transition: all 0.3s;

  &.active {
    background: var(--accent-primary);
    color: white;
  }

  &.completed {
    background: var(--success);
    color: white;
  }
}

.demo-main {
  min-height: 400px;
  background: var(--bg-secondary);
  border-radius: 8px;
  margin-bottom: 20px;
  overflow: hidden;
}

.ready-content {
  height: 400px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  gap: 16px;
}

.playing-content {
  display: grid;
  grid-template-columns: 2fr 1fr;
  height: 400px;
}

.demo-visual {
  padding: 16px;
}

.demo-info {
  padding: 24px;
  background: var(--bg-card);
  border-left: 1px solid var(--border-color);

  h3 {
    margin: 0 0 12px 0;
    color: var(--text-primary);
  }

  p {
    color: var(--text-secondary);
    margin: 0 0 20px 0;
    line-height: 1.6;
  }
}

.demo-stats {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.demo-stat {
  display: flex;
  justify-content: space-between;
  padding: 12px;
  background: var(--bg-secondary);
  border-radius: 6px;

  .stat-label {
    color: var(--text-secondary);
  }

  .stat-value {
    font-weight: 600;
    color: var(--accent-primary);
  }
}

.demo-controls {
  display: flex;
  align-items: center;
  gap: 16px;
}

.step-progress {
  flex: 1;
}

.cases-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.cases-grid {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.case-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  background: var(--bg-secondary);
  border-radius: 8px;
}

.case-image {
  width: 48px;
  height: 48px;
  background: var(--bg-card);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--accent-primary);
}

.case-info {
  flex: 1;
}

.case-title {
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.case-date {
  font-size: 12px;
  color: var(--text-secondary);
}
</style>
