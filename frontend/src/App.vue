<template>
  <router-view v-slot="{ Component }">
    <transition name="fade" mode="out-in">
      <component :is="Component" />
    </transition>
  </router-view>
</template>

<script setup>
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  height: 100%;
  font-family: 'Noto Sans SC', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

body {
  background-color: #0a1628;
  color: #e0e6ed;
}

/* 全局CSS变量 */
:root {
  --bg-primary: #0a1628;
  --bg-secondary: #111d2e;
  --bg-card: #1a2942;
  --bg-hover: #243447;
  --accent-primary: #00b4d8;
  --accent-secondary: #0077b6;
  --text-primary: #e0e6ed;
  --text-secondary: #8b9dc3;
  --border-color: #2a3f5f;
  --success: #00c853;
  --warning: #ffd600;
  --danger: #ff6d00;
  --error: #d50000;
}

/* 页面过渡动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: var(--bg-secondary);
}

::-webkit-scrollbar-thumb {
  background: var(--border-color);
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: var(--accent-primary);
}

/* Element Plus 深色主题覆盖 */
.el-button--primary {
  --el-button-bg-color: var(--accent-primary);
  --el-button-border-color: var(--accent-primary);
  --el-button-hover-bg-color: var(--accent-secondary);
  --el-button-hover-border-color: var(--accent-secondary);
}

.el-card {
  --el-card-bg-color: var(--bg-card);
  --el-card-border-color: var(--border-color);
}

.el-table {
  --el-table-bg-color: transparent;
  --el-table-tr-bg-color: var(--bg-card);
  --el-table-header-bg-color: var(--bg-secondary);
  --el-table-row-hover-bg-color: var(--bg-hover);
}
</style>
