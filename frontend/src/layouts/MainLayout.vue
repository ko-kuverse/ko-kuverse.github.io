<template>
  <div class="main-layout">
    <!-- 侧边栏 -->
    <aside class="sidebar" :class="{ collapsed: isCollapsed }">
      <div class="logo">
        <el-icon class="logo-icon"><Monitor /></el-icon>
        <span v-show="!isCollapsed" class="logo-text">一纤感知</span>
      </div>
      
      <el-menu
        :default-active="$route.path"
        :collapse="isCollapsed"
        :collapse-transition="false"
        router
        class="sidebar-menu"
        background-color="transparent"
        text-color="#8b9dc3"
        active-text-color="#00b4d8"
      >
        <el-menu-item v-for="route in menuRoutes" :key="route.path" :index="route.path">
          <el-icon>
            <component :is="route.meta.icon" />
          </el-icon>
          <template #title>{{ route.meta.title }}</template>
        </el-menu-item>
      </el-menu>
    </aside>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 顶部导航 -->
      <header class="top-header">
        <div class="header-left">
          <el-button
            type="text"
            class="collapse-btn"
            @click="toggleSidebar"
          >
            <el-icon><Fold v-if="!isCollapsed" /><Expand v-else /></el-icon>
          </el-button>
          <breadcrumb />
        </div>
        
        <div class="header-right">
          <!-- 系统状态指示器 -->
          <div class="status-indicators">
            <div class="status-item">
              <span class="status-dot" :class="systemStatus.das ? 'online' : 'offline'"></span>
              <span class="status-label">DAS</span>
            </div>
          </div>

          <!-- 预警通知 -->
          <el-badge :value="alertCount" class="alert-badge" v-if="alertCount > 0">
            <el-button type="text" @click="$router.push('/alerts')">
              <el-icon><Bell /></el-icon>
            </el-button>
          </el-badge>
          <el-button v-else type="text" @click="$router.push('/alerts')">
            <el-icon><Bell /></el-icon>
          </el-button>

          <!-- 用户信息 -->
          <el-dropdown>
            <span class="user-info">
              <el-avatar :size="32" :icon="UserFilled" />
              <span class="username">管理员</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item>个人设置</el-dropdown-item>
                <el-dropdown-item divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <!-- 页面内容 -->
      <main class="page-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import { UserFilled } from '@element-plus/icons-vue'
import { useAlertStore } from '@/stores/alert'

const route = useRoute()
const alertStore = useAlertStore()

const isCollapsed = ref(false)
const systemStatus = ref({
  das: true
})

const alertCount = computed(() => alertStore.activeAlerts.length)

const menuRoutes = [
  { path: '/dashboard', meta: { title: '实时监测', icon: 'Monitor' } },
  { path: '/monitoring/das', meta: { title: 'DAS声波监测', icon: 'Phone' } },
  { path: '/analytics', meta: { title: '数据分析', icon: 'DataAnalysis' } },
  { path: '/alerts', meta: { title: '预警管理', icon: 'Warning' } },
  { path: '/demo', meta: { title: '演示模式', icon: 'VideoPlay' } },
  { path: '/settings', meta: { title: '系统设置', icon: 'Setting' } }
]

const toggleSidebar = () => {
  isCollapsed.value = !isCollapsed.value
}
</script>

<style scoped lang="scss">
.main-layout {
  display: flex;
  height: 100vh;
  background-color: var(--bg-primary);
}

.sidebar {
  width: 220px;
  background: linear-gradient(180deg, var(--bg-secondary) 0%, var(--bg-primary) 100%);
  border-right: 1px solid var(--border-color);
  transition: width 0.3s;
  display: flex;
  flex-direction: column;

  &.collapsed {
    width: 64px;
  }
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  border-bottom: 1px solid var(--border-color);

  .logo-icon {
    font-size: 28px;
    color: var(--accent-primary);
  }

  .logo-text {
    font-size: 18px;
    font-weight: 600;
    color: var(--text-primary);
    background: linear-gradient(90deg, var(--accent-primary), var(--accent-secondary));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
}

.sidebar-menu {
  flex: 1;
  border-right: none;

  :deep(.el-menu-item) {
    height: 50px;
    line-height: 50px;
    margin: 4px 8px;
    border-radius: 8px;

    &:hover {
      background-color: var(--bg-hover);
    }

    &.is-active {
      background-color: rgba(0, 180, 216, 0.1);
    }
  }
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.top-header {
  height: 60px;
  background-color: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.collapse-btn {
  color: var(--text-secondary);
  font-size: 18px;

  &:hover {
    color: var(--accent-primary);
  }
}

.header-right {
  display: flex;
  align-items: center;
  gap: 20px;
}

.status-indicators {
  display: flex;
  gap: 16px;
  padding-right: 20px;
  border-right: 1px solid var(--border-color);
}

.status-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;

  &.online {
    background-color: var(--success);
    box-shadow: 0 0 8px var(--success);
  }

  &.offline {
    background-color: var(--text-secondary);
  }
}

.status-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.alert-badge {
  :deep(.el-badge__content) {
    background-color: var(--error);
  }
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: var(--text-primary);

  .username {
    font-size: 14px;
  }
}

.page-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
}
</style>
