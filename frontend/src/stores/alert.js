import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAlertStore = defineStore('alert', () => {
  // State
  const activeAlerts = ref([
    {
      id: 1,
      level: 'warning',
      type: '冲击地压',
      location: '巷道A-1200m',
      description: '检测到异常振动信号，振幅超过阈值',
      timestamp: new Date(Date.now() - 5 * 60000).toISOString(),
      status: 'unconfirmed',
      confidence: 0.85
    },
    {
      id: 2,
      level: 'danger',
      type: '冲击地压',
      location: '巷道B-800m',
      description: 'DAS代理迹短时能量突增，触发报警阈值',
      timestamp: new Date(Date.now() - 15 * 60000).toISOString(),
      status: 'confirmed',
      confidence: 0.92
    },
    {
      id: 3,
      level: 'info',
      type: '机械振动',
      location: '巷道C-1500m',
      description: '检测到低幅值周期性振动，已归档为设备背景噪声',
      timestamp: new Date(Date.now() - 30 * 60000).toISOString(),
      status: 'resolved',
      confidence: 0.65
    }
  ])

  const alertHistory = ref([])

  // Getters
  const unconfirmedCount = computed(() => 
    activeAlerts.value.filter(a => a.status === 'unconfirmed').length
  )

  const warningCount = computed(() => 
    activeAlerts.value.filter(a => a.level === 'warning').length
  )

  const dangerCount = computed(() => 
    activeAlerts.value.filter(a => a.level === 'danger').length
  )

  // Actions
  const addAlert = (alert) => {
    activeAlerts.value.unshift({
      id: Date.now(),
      timestamp: new Date().toISOString(),
      status: 'unconfirmed',
      ...alert
    })
  }

  const confirmAlert = (id) => {
    const alert = activeAlerts.value.find(a => a.id === id)
    if (alert) {
      alert.status = 'confirmed'
    }
  }

  const resolveAlert = (id) => {
    const alert = activeAlerts.value.find(a => a.id === id)
    if (alert) {
      alert.status = 'resolved'
      alertHistory.value.unshift({ ...alert, resolvedAt: new Date().toISOString() })
      activeAlerts.value = activeAlerts.value.filter(a => a.id !== id)
    }
  }

  const dismissAlert = (id) => {
    activeAlerts.value = activeAlerts.value.filter(a => a.id !== id)
  }

  // 模拟生成新预警
  const generateMockAlert = () => {
    const types = ['冲击地压', '爆破作业', '机械振动', '异常噪声']
    const locations = ['巷道A-1200m', '巷道B-800m', '巷道C-1500m', '巷道D-2000m']
    const levels = ['info', 'warning', 'danger']
    
    const randomType = types[Math.floor(Math.random() * types.length)]
    const randomLocation = locations[Math.floor(Math.random() * locations.length)]
    const randomLevel = levels[Math.floor(Math.random() * levels.length)]
    
    addAlert({
      level: randomLevel,
      type: randomType,
      location: randomLocation,
      description: `检测到${randomType}相关异常信号`,
      confidence: Math.random() * 0.3 + 0.7
    })
  }

  return {
    activeAlerts,
    alertHistory,
    unconfirmedCount,
    warningCount,
    dangerCount,
    addAlert,
    confirmAlert,
    resolveAlert,
    dismissAlert,
    generateMockAlert
  }
})
