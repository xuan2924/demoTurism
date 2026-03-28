import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/Home.vue'),
    meta: { title: '首页 - 个性化旅游系统' }
  },
  {
    path: '/map',
    name: 'Map',
    component: () => import('@/views/Map.vue'),
    meta: { title: '地图导航 - 个性化旅游系统' }
  },
  {
    path: '/diary',
    name: 'DiaryList',
    component: () => import('@/views/DiaryList.vue'),
    meta: { title: '日记广场 - 个性化旅游系统' }
  },
  {
    path: '/diary/create',
    name: 'DiaryCreate',
    component: () => import('@/views/DiaryCreate.vue'),
    meta: { title: '创建日记 - 个性化旅游系统', requiresAuth: true }
  },
  {
    path: '/diary/:id',
    name: 'DiaryDetail',
    component: () => import('@/views/DiaryDetail.vue'),
    meta: { title: '日记详情 - 个性化旅游系统' }
  },
  {
    path: '/food',
    name: 'FoodList',
    component: () => import('@/views/FoodList.vue'),
    meta: { title: '美食推荐 - 个性化旅游系统' }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录 - 个性化旅游系统' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { title: '注册 - 个性化旅游系统' }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/Profile.vue'),
    meta: { title: '个人中心 - 个性化旅游系统', requiresAuth: true }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: { title: '页面未找到 - 个性化旅游系统' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  // 设置页面标题
  document.title = to.meta.title || '个性化旅游系统'
  
  // 检查是否需要登录
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    next('/login')
    return
  }
  
  next()
})

export default router
