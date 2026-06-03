<template>
  <div class="proxy-trace-chart" :style="{ height: props.height }">
    <div ref="chartRef" class="chart-container"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: {
    type: Array,
    default: () => []
  },
  events: {
    type: Array,
    default: () => []
  },
  height: {
    type: String,
    default: '350px'
  }
})

const chartRef = ref(null)
let chart = null

const initChart = () => {
  if (!chartRef.value) return
  
  chart = echarts.init(chartRef.value, 'dark')
  updateChart()
}

const updateChart = () => {
  if (!chart) return
  
  const series = [{
    type: 'line',
    data: props.data.map(d => d.value),
    smooth: true,
    symbol: 'none',
    lineStyle: {
      color: '#00b4d8',
      width: 2
    },
    areaStyle: {
      color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
        { offset: 0, color: 'rgba(0, 180, 216, 0.3)' },
        { offset: 1, color: 'rgba(0, 180, 216, 0.05)' }
      ])
    }
  }]
  
  // Add event markers
  if (props.events && props.events.length > 0) {
    const markLineData = props.events.map(event => ({
      xAxis: event.time * 10,
      label: {
        formatter: event.type,
        color: getEventColor(event.type)
      },
      lineStyle: {
        color: getEventColor(event.type),
        type: 'dashed'
      }
    }))
    
    const markPointData = props.events.map(event => ({
      coord: [event.time * 10, event.amplitude],
      value: event.amplitude.toFixed(2),
      itemStyle: {
        color: getEventColor(event.type)
      }
    }))
    
    series[0].markLine = {
      silent: true,
      data: markLineData
    }
    
    series[0].markPoint = {
      data: markPointData
    }
  }
  
  const option = {
    backgroundColor: 'transparent',
    grid: {
      left: 60,
      right: 40,
      top: 40,
      bottom: 40
    },
    xAxis: {
      type: 'category',
      data: props.data.map((d, i) => (i * 0.1).toFixed(1)),
      name: '时间 (s)',
      nameTextStyle: { color: '#8b9dc3' },
      axisLine: { lineStyle: { color: '#2a3f5f' } },
      axisLabel: { color: '#8b9dc3' },
      splitLine: { show: false }
    },
    yAxis: {
      type: 'value',
      name: 'RMS 振幅',
      nameTextStyle: { color: '#8b9dc3' },
      axisLine: { lineStyle: { color: '#2a3f5f' } },
      axisLabel: { color: '#8b9dc3' },
      splitLine: { lineStyle: { color: '#1a2942' } }
    },
    series,
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(10, 22, 40, 0.9)',
      borderColor: '#2a3f5f',
      textStyle: { color: '#e0e6ed' },
      formatter: (params) => {
        const p = params[0]
        return `时间: ${p.name}s<br/>振幅: ${p.value.toFixed(3)}`
      }
    }
  }
  
  chart.setOption(option)
}

const getEventColor = (type) => {
  const colors = {
    '微震': '#00b4d8',
    '爆破': '#d50000',
    '机械振动': '#ff6d00'
  }
  return colors[type] || '#8b9dc3'
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', () => chart?.resize())
})

onUnmounted(() => {
  chart?.dispose()
  window.removeEventListener('resize', () => chart?.resize())
})

watch(() => [props.data, props.events], updateChart, { deep: true })
</script>

<style scoped>
.proxy-trace-chart {
  width: 100%;
}

.chart-container {
  width: 100%;
  height: 100%;
}
</style>
