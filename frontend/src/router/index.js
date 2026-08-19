import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    children: [
      { path: '', redirect: '/dashboard' },
      { path: 'dashboard', name: 'Dashboard', component: () => import('../views/Dashboard.vue'), meta: { title: '投研总览' } },
      { path: 'stock/:code', name: 'StockDetail', component: () => import('../views/StockDetail.vue'), meta: { title: '个股研判' } },
      { path: 'watchlist', name: 'Watchlist', component: () => import('../views/Watchlist.vue'), meta: { title: '自选监控' } },
      { path: 'reports', name: 'Reports', component: () => import('../views/Reports.vue'), meta: { title: '研判报告' } }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.afterEach((to) => {
  document.title = to.meta.title ? `${to.meta.title} · 智能投研助手` : '智能投研助手'
})

export default router
