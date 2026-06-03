/**
 * Vue Router 配置与全局前置守卫。
 *
 * - 路由：
 *   - /login           登录页（无需鉴权）
 *   - /                Layout 容器，重定向到 /dashboard
 *   - /dashboard       工作台
 *   - /knowledge       知识库管理
 *   - /chat            智能问答
 *   - /users           用户管理
 *   - /kg              知识图谱
 *   - /config          系统配置
 * - 守卫：除 /login 外，无 token 一律跳转登录页。
 */
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginPage.vue'),
  },
  {
    path: '/',
    component: () => import('@/views/LayoutPage.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', name: 'Dashboard', component: () => import('@/views/DashboardPage.vue') },
      { path: 'knowledge', name: 'Knowledge', component: () => import('@/views/KnowledgePage.vue') },
      { path: 'chat', name: 'Chat', component: () => import('@/views/ChatPage.vue') },
      { path: 'users', name: 'Users', component: () => import('@/views/UsersPage.vue') },
      { path: 'kg', name: 'KG', component: () => import('@/views/KGPage.vue') },
      { path: 'config', name: 'Config', component: () => import('@/views/ConfigPage.vue') },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

/**
 * 全局前置守卫：未携带 token 访问受保护页面时强制跳转 /login。
 * @param {Route} to   目标路由
 * @param {Route} from 来源路由
 * @param {Function} next  控制跳转
 */
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.name !== 'Login' && !token) {
    next({ name: 'Login' })
  } else {
    next()
  }
})

export default router
