import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

const STREAM_PROTOCOL_VERSION = 'das-stream.v1'
const DEFAULT_STREAM_URL = import.meta.env.VITE_DAS_WS_URL || 'ws://127.0.0.1:8765/das/stream'

export const useDasStore = defineStore('das', () => {
  // 模拟DAS数据状态
  const channels = ref(52)
  const samplingRate = ref(500) // Hz
  const gaugeLength = ref(10) // m
  const channelSpacing = ref(20.42) // m
  const channelStart = ref(0)
  const streamUrl = ref(DEFAULT_STREAM_URL)
  const connectionStatus = ref('idle')
  const streamError = ref('')
  const latestFrame = ref(null)
  const maxWaterfallRows = ref(160)
  const maxProxyPoints = ref(400)
  let socket = null
  
  // 实时数据
  const realtimeData = ref([])
  
  // 瀑布图数据
  const waterfallData = ref([])
  
  // 代理迹数据
  const proxyTrace = ref([])
  
  // 检测到的事件
  const detectedEvents = ref([])
  
  // 统计信息
  const stats = ref({
    maxAmplitude: 0,
    maxAmplitudeChannel: 0,
    avgAmplitude: 0,
    eventCount: 0
  })

  const isStreamConnected = computed(() => connectionStatus.value === 'connected')

  // 生成模拟瀑布图数据
  const generateWaterfallData = () => {
    const timeSteps = 100
    const channelCount = channels.value
    const data = []
    
    for (let t = 0; t < timeSteps; t++) {
      const row = []
      for (let ch = 0; ch < channelCount; ch++) {
        // 基础噪声
        let value = (Math.random() - 0.5) * 2
        
        // 添加一些"事件"
        if (t > 30 && t < 50 && ch > 20 && ch < 35) {
          value += Math.sin((t - 30) * 0.3) * 5 * Math.exp(-Math.pow(t - 40, 2) / 50)
        }
        if (t > 60 && t < 80 && ch > 10 && ch < 25) {
          value += Math.sin((t - 60) * 0.5) * 8 * Math.exp(-Math.pow(t - 70, 2) / 30)
        }
        
        row.push(value)
      }
      data.push(row)
    }
    
    waterfallData.value = data
    return data
  }

  // 生成代理迹数据
  const generateProxyTrace = () => {
    const dataPoints = 200
    const data = []
    
    for (let i = 0; i < dataPoints; i++) {
      let value = Math.random() * 0.5
      
      // 添加事件峰值
      if (i > 60 && i < 80) {
        value += 3 * Math.exp(-Math.pow(i - 70, 2) / 50)
      }
      if (i > 140 && i < 160) {
        value += 5 * Math.exp(-Math.pow(i - 150, 2) / 30)
      }
      
      data.push({
        time: i * 0.1,
        value: value
      })
    }
    
    proxyTrace.value = data
    return data
  }

  // 生成模拟事件
  const generateMockEvents = () => {
    const events = [
      {
        id: 1,
        time: 7.2,
        channel: 25,
        type: '微震',
        amplitude: 3.5,
        confidence: 0.85
      },
      {
        id: 2,
        time: 15.8,
        channel: 18,
        type: '爆破',
        amplitude: 8.2,
        confidence: 0.92
      },
      {
        id: 3,
        time: 12.5,
        channel: 42,
        type: '机械振动',
        amplitude: 2.1,
        confidence: 0.68
      }
    ]
    
    detectedEvents.value = events
    stats.value.eventCount = events.length
    return events
  }

  // 更新实时数据
  const updateRealtimeData = () => {
    const newData = []
    for (let ch = 0; ch < channels.value; ch++) {
      newData.push({
        channel: ch,
        value: (Math.random() - 0.5) * 4,
        timestamp: Date.now()
      })
    }
    realtimeData.value = newData
    
    // 更新统计
    const values = newData.map(d => Math.abs(d.value))
    stats.value.maxAmplitude = Math.max(...values)
    stats.value.maxAmplitudeChannel = values.indexOf(stats.value.maxAmplitude)
    stats.value.avgAmplitude = values.reduce((a, b) => a + b, 0) / values.length
  }

  const trimRollingWindow = (target, maxLength) => {
    if (target.value.length > maxLength.value) {
      target.value.splice(0, target.value.length - maxLength.value)
    }
  }

  const validateStreamFrame = (frame) => {
    if (!frame || frame.protocolVersion !== STREAM_PROTOCOL_VERSION || frame.messageType !== 'das-frame') {
      throw new Error('不支持的DAS实时流协议')
    }
    if (!Array.isArray(frame.waterfallRow) || !Array.isArray(frame.realtimeData)) {
      throw new Error('DAS实时流帧缺少数组数据')
    }
    if (frame.waterfallRow.length !== frame.channels || frame.realtimeData.length !== frame.channels) {
      throw new Error('DAS实时流帧通道数量不一致')
    }
    if (!frame.proxyPoint || typeof frame.proxyPoint.value !== 'number') {
      throw new Error('DAS实时流帧缺少代理迹数据')
    }
  }

  const applyStreamFrame = (frame) => {
    validateStreamFrame(frame)

    latestFrame.value = frame
    channels.value = frame.channels
    samplingRate.value = frame.samplingRate
    channelStart.value = frame.channelStart

    waterfallData.value.push(frame.waterfallRow)
    trimRollingWindow(waterfallData, maxWaterfallRows)

    proxyTrace.value.push(frame.proxyPoint)
    trimRollingWindow(proxyTrace, maxProxyPoints)

    realtimeData.value = frame.realtimeData

    if (Array.isArray(frame.events) && frame.events.length > 0) {
      detectedEvents.value = [...frame.events, ...detectedEvents.value].slice(0, 100)
    }

    stats.value = {
      ...stats.value,
      ...frame.stats
    }
  }

  const connectStream = (url = streamUrl.value) => {
    streamUrl.value = url || DEFAULT_STREAM_URL
    streamError.value = ''

    if (socket && (socket.readyState === WebSocket.OPEN || socket.readyState === WebSocket.CONNECTING)) {
      return Promise.resolve()
    }

    connectionStatus.value = 'connecting'

    return new Promise((resolve, reject) => {
      try {
        socket = new WebSocket(streamUrl.value)
      } catch (error) {
        connectionStatus.value = 'error'
        streamError.value = error.message
        reject(error)
        return
      }

      socket.onopen = () => {
        connectionStatus.value = 'connected'
        streamError.value = ''
        resolve()
      }

      socket.onmessage = (event) => {
        try {
          applyStreamFrame(JSON.parse(event.data))
        } catch (error) {
          streamError.value = error.message
          connectionStatus.value = 'error'
        }
      }

      socket.onerror = () => {
        streamError.value = `无法连接DAS实时流: ${streamUrl.value}`
        connectionStatus.value = 'error'
        reject(new Error(streamError.value))
      }

      socket.onclose = () => {
        if (connectionStatus.value !== 'error') {
          connectionStatus.value = 'disconnected'
        }
        socket = null
      }
    })
  }

  const disconnectStream = () => {
    if (socket) {
      socket.close(1000, 'manual disconnect')
      socket = null
    }
    connectionStatus.value = 'disconnected'
  }

  const resetStreamData = () => {
    waterfallData.value = []
    proxyTrace.value = []
    realtimeData.value = []
    detectedEvents.value = []
    latestFrame.value = null
    stats.value = {
      maxAmplitude: 0,
      maxAmplitudeChannel: 0,
      avgAmplitude: 0,
      eventCount: 0
    }
  }

  // 初始化数据
  const initData = () => {
    generateWaterfallData()
    generateProxyTrace()
    generateMockEvents()
    updateRealtimeData()
  }

  return {
    channels,
    samplingRate,
    gaugeLength,
    channelSpacing,
    channelStart,
    streamUrl,
    connectionStatus,
    streamError,
    latestFrame,
    isStreamConnected,
    realtimeData,
    waterfallData,
    proxyTrace,
    detectedEvents,
    stats,
    generateWaterfallData,
    generateProxyTrace,
    generateMockEvents,
    updateRealtimeData,
    applyStreamFrame,
    connectStream,
    disconnectStream,
    resetStreamData,
    initData
  }
})
