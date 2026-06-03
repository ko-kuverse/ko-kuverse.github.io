<template>
  <div ref="containerRef" class="mine-scene"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as THREE from 'three'

const containerRef = ref(null)
let scene, camera, renderer, animationId
let tunnelMesh, fiberCable, riskMarkers = []

const initScene = () => {
  if (!containerRef.value) return
  
  const container = containerRef.value
  const width = container.clientWidth
  const height = container.clientHeight
  
  // Scene
  scene = new THREE.Scene()
  scene.background = new THREE.Color(0x0a1628)
  
  // Camera
  camera = new THREE.PerspectiveCamera(60, width / height, 0.1, 1000)
  camera.position.set(0, 20, 40)
  camera.lookAt(0, 0, 0)
  
  // Renderer
  renderer = new THREE.WebGLRenderer({ antialias: true })
  renderer.setSize(width, height)
  renderer.setPixelRatio(window.devicePixelRatio)
  container.appendChild(renderer.domElement)
  
  // Lighting
  const ambientLight = new THREE.AmbientLight(0x404040, 0.5)
  scene.add(ambientLight)
  
  const pointLight = new THREE.PointLight(0x00b4d8, 1, 100)
  pointLight.position.set(10, 20, 10)
  scene.add(pointLight)
  
  // Create tunnel
  createTunnel()
  
  // Create fiber cable
  createFiberCable()
  
  // Create risk markers
  createRiskMarkers()
  
  // Start animation
  animate()
}

const createTunnel = () => {
  // Main tunnel
  const tunnelGeometry = new THREE.CylinderGeometry(8, 8, 60, 32, 1, true)
  const tunnelMaterial = new THREE.MeshPhongMaterial({
    color: 0x1a2942,
    side: THREE.DoubleSide,
    transparent: true,
    opacity: 0.8
  })
  tunnelMesh = new THREE.Mesh(tunnelGeometry, tunnelMaterial)
  tunnelMesh.rotation.z = Math.PI / 2
  scene.add(tunnelMesh)
  
  // Tunnel floor
  const floorGeometry = new THREE.PlaneGeometry(60, 16)
  const floorMaterial = new THREE.MeshPhongMaterial({ color: 0x111d2e })
  const floor = new THREE.Mesh(floorGeometry, floorMaterial)
  floor.rotation.x = -Math.PI / 2
  floor.position.y = -4
  scene.add(floor)
  
  // Support pillars
  for (let i = -20; i <= 20; i += 10) {
    const pillarGeometry = new THREE.CylinderGeometry(0.5, 0.5, 8, 16)
    const pillarMaterial = new THREE.MeshPhongMaterial({ color: 0x2a3f5f })
    const pillar = new THREE.Mesh(pillarGeometry, pillarMaterial)
    pillar.position.set(i, 0, -6)
    scene.add(pillar)
    
    const pillar2 = pillar.clone()
    pillar2.position.set(i, 0, 6)
    scene.add(pillar2)
  }
}

const createFiberCable = () => {
  // Create a curved path for the fiber cable
  const curve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-25, -2, 0),
    new THREE.Vector3(-10, -1, 2),
    new THREE.Vector3(0, -1.5, -1),
    new THREE.Vector3(10, -1, 1),
    new THREE.Vector3(25, -2, 0)
  ])
  
  const tubeGeometry = new THREE.TubeGeometry(curve, 64, 0.15, 8, false)
  const tubeMaterial = new THREE.MeshPhongMaterial({
    color: 0x00b4d8,
    emissive: 0x0077b6,
    emissiveIntensity: 0.3
  })
  fiberCable = new THREE.Mesh(tubeGeometry, tubeMaterial)
  scene.add(fiberCable)
  
  // Add data flow particles along the cable
  const particleCount = 20
  const particleGeometry = new THREE.SphereGeometry(0.1, 8, 8)
  const particleMaterial = new THREE.MeshBasicMaterial({
    color: 0x00ff88,
    transparent: true,
    opacity: 0.8
  })
  
  for (let i = 0; i < particleCount; i++) {
    const particle = new THREE.Mesh(particleGeometry, particleMaterial)
    particle.userData = { progress: i / particleCount, speed: 0.002 + Math.random() * 0.001 }
    scene.add(particle)
    riskMarkers.push(particle)
  }
}

const createRiskMarkers = () => {
  // Risk locations
  const riskLocations = [
    { x: -8, y: 0, z: 0, level: 'warning' },
    { x: 12, y: 0, z: 0, level: 'danger' }
  ]
  
  riskLocations.forEach(loc => {
    const color = loc.level === 'danger' ? 0xd50000 : 0xff6d00
    
    // Pulse ring
    const ringGeometry = new THREE.RingGeometry(1, 1.2, 32)
    const ringMaterial = new THREE.MeshBasicMaterial({
      color: color,
      transparent: true,
      opacity: 0.6,
      side: THREE.DoubleSide
    })
    const ring = new THREE.Mesh(ringGeometry, ringMaterial)
    ring.position.set(loc.x, loc.y, loc.z)
    ring.rotation.x = -Math.PI / 2
    ring.userData = { isPulse: true, scale: 1 }
    scene.add(ring)
    riskMarkers.push(ring)
    
    // Center marker
    const markerGeometry = new THREE.SphereGeometry(0.5, 16, 16)
    const markerMaterial = new THREE.MeshBasicMaterial({ color: color })
    const marker = new THREE.Mesh(markerGeometry, markerMaterial)
    marker.position.set(loc.x, loc.y, loc.z)
    scene.add(marker)
  })
}

const animate = () => {
  animationId = requestAnimationFrame(animate)
  
  // Animate data flow particles
  riskMarkers.forEach(marker => {
    if (marker.userData.progress !== undefined) {
      marker.userData.progress += marker.userData.speed
      if (marker.userData.progress > 1) marker.userData.progress = 0
      
      const curve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(-25, -2, 0),
        new THREE.Vector3(-10, -1, 2),
        new THREE.Vector3(0, -1.5, -1),
        new THREE.Vector3(10, -1, 1),
        new THREE.Vector3(25, -2, 0)
      ])
      
      const point = curve.getPoint(marker.userData.progress)
      marker.position.copy(point)
    }
    
    // Animate pulse rings
    if (marker.userData.isPulse) {
      marker.userData.scale += 0.01
      if (marker.userData.scale > 2) marker.userData.scale = 1
      marker.scale.set(marker.userData.scale, marker.userData.scale, 1)
      marker.material.opacity = 0.6 * (2 - marker.userData.scale)
    }
  })
  
  // Rotate camera slowly
  const time = Date.now() * 0.0001
  camera.position.x = Math.sin(time) * 40
  camera.position.z = Math.cos(time) * 40
  camera.lookAt(0, 0, 0)
  
  renderer.render(scene, camera)
}

const handleResize = () => {
  if (!containerRef.value || !camera || !renderer) return
  
  const width = containerRef.value.clientWidth
  const height = containerRef.value.clientHeight
  
  camera.aspect = width / height
  camera.updateProjectionMatrix()
  renderer.setSize(width, height)
}

onMounted(() => {
  initScene()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (animationId) cancelAnimationFrame(animationId)
  window.removeEventListener('resize', handleResize)
  if (renderer) {
    renderer.dispose()
    containerRef.value?.removeChild(renderer.domElement)
  }
})
</script>

<style scoped>
.mine-scene {
  width: 100%;
  height: 100%;
  overflow: hidden;
  border-radius: 4px;
}
</style>
