import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '@/layouts/MainLayout.vue'

const routes = [
  {
    path: '/',
    component: MainLayout,
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/Index.vue'),
        meta: { title: '实时监测', icon: 'Monitor' }
      },
      {
        path: 'monitoring/das',
        name: 'DasMonitoring',
        component: () => import('@/views/monitoring/DasDetail.vue'),
        meta: { title: 'DAS声波监测', icon: 'Wave' }
      },
      {
        path: 'analytics',
        name: 'Analytics',
        component: () => import('@/views/analytics/Index.vue'),
        meta: { title: '数据分析', icon: 'DataAnalysis' }
      },
      {
        path: 'alerts',
        name: 'Alerts',
        component: () => import('@/views/alerts/Index.vue'),
        meta: { title: '预警管理', icon: 'Warning' }
      },
      {
        path: 'demo',
        name: 'Demo',
        component: () => import('@/views/demo/Index.vue'),
        meta: { title: '演示模式', icon: 'VideoPlay' }
      },
      {
        path: 'settings',
        name: 'Settings',
        component: () => import('@/views/settings/Index.vue'),
        meta: { title: '系统设置', icon: 'Setting' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
