<template>
  <div class="waterfall-plot" :style="{ height: props.height }">
    <canvas ref="canvasRef" class="waterfall-canvas"></canvas>
    <div class="plot-overlay">
      <div class="color-scale">
        <span class="scale-label">-{{ maxValue.toFixed(1) }}</span>
        <div class="scale-bar"></div>
        <span class="scale-label">+{{ maxValue.toFixed(1) }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'

const props = defineProps({
  data: {
    type: Array,
    default: () => []
  },
  height: {
    type: String,
    default: '200px'
  },
  maxValue: {
    type: Number,
    default: 10
  }
})

const canvasRef = ref(null)
let animationId = null

// Seismic colormap
const getSeismicColor = (value, maxVal) => {
  const normalized = Math.max(-1, Math.min(1, value / maxVal))
  
  if (normalized < 0) {
    // Blue to white
    const intensity = 1 + normalized
    return {
      r: Math.floor(255 * intensity),
      g: Math.floor(255 * intensity),
      b: 255
    }
  } else {
    // White to red
    const intensity = 1 - normalized
    return {
      r: 255,
      g: Math.floor(255 * intensity),
      b: Math.floor(255 * intensity)
    }
  }
}

const drawWaterfall = () => {
  const canvas = canvasRef.value
  if (!canvas || !props.data.length) return
  
  const ctx = canvas.getContext('2d')
  const rect = canvas.getBoundingClientRect()
  
  canvas.width = rect.width
  canvas.height = rect.height
  
  const data = props.data
  const rows = data.length
  const cols = data[0]?.length || 0
  
  if (rows === 0 || cols === 0) return
  
  const cellWidth = rect.width / cols
  const cellHeight = rect.height / rows
  
  // Draw each cell
  for (let row = 0; row < rows; row++) {
    for (let col = 0; col < cols; col++) {
      const value = data[row][col]
      const color = getSeismicColor(value, props.maxValue)
      
      ctx.fillStyle = `rgb(${color.r}, ${color.g}, ${color.b})`
      ctx.fillRect(col * cellWidth, row * cellHeight, cellWidth + 1, cellHeight + 1)
    }
  }
  
  // Draw grid lines
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.1)'
  ctx.lineWidth = 0.5
  
  for (let col = 0; col <= cols; col += 10) {
    ctx.beginPath()
    ctx.moveTo(col * cellWidth, 0)
    ctx.lineTo(col * cellWidth, rect.height)
    ctx.stroke()
  }
  
  for (let row = 0; row <= rows; row += 20) {
    ctx.beginPath()
    ctx.moveTo(0, row * cellHeight)
    ctx.lineTo(rect.width, row * cellHeight)
    ctx.stroke()
  }
}

const animate = () => {
  drawWaterfall()
  animationId = requestAnimationFrame(animate)
}

onMounted(() => {
  drawWaterfall()
  window.addEventListener('resize', drawWaterfall)
})

onUnmounted(() => {
  if (animationId) cancelAnimationFrame(animationId)
  window.removeEventListener('resize', drawWaterfall)
})

watch(() => props.data, () => {
  drawWaterfall()
}, { deep: true })
</script>

<style scoped>
.waterfall-plot {
  position: relative;
  width: 100%;
  overflow: hidden;
  border-radius: 4px;
  background: #0a1628;
}

.waterfall-canvas {
  width: 100%;
  height: 100%;
  display: block;
}

.plot-overlay {
  position: absolute;
  right: 8px;
  top: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.color-scale {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  background: rgba(0, 0, 0, 0.7);
  padding: 4px;
  border-radius: 4px;
}

.scale-label {
  font-size: 10px;
  color: #8b9dc3;
}

.scale-bar {
  width: 12px;
  height: 80px;
  background: linear-gradient(to top, 
    rgb(0, 0, 255) 0%,
    rgb(255, 255, 255) 50%,
    rgb(255, 0, 0) 100%
  );
  border-radius: 2px;
}
</style>
