<!--
  主布局：左侧菜单 + 右侧 router-view。
  菜单项硬编码，当前路由高亮通过 activeMenu 计算属性控制。
-->
<template>
  <div class="app-layout">
    <aside class="sidebar">
      <div class="logo">
        <div class="logo-icon">💡</div>
        企业智能问答
      </div>
      <div class="nav">
        <div v-for="item in menuItems" :key="item.path"
             class="nav-item"
             :class="{ active: activeMenu === item.path }"
             @click="navigate(item.path)">
          <span class="nav-icon">{{ item.icon }}</span>
          {{ item.label }}
        </div>
      </div>
      <div class="user-info">
        <div class="avatar">管</div>
        <div>
          <div style="font-size:13px;color:#fff;">{{ userInfo?.username || 'admin' }}</div>
          <div style="font-size:11px;color:rgba(255,255,255,.45);">{{ userInfo?.role === 'admin' ? '管理员' : '普通用户' }}</div>
        </div>
      </div>
    </aside>
    <div class="main-content">
      <router-view />
    </div>
  </div>
</template>

<script setup>
/**
 * 布局组件逻辑：
 * - 加载当前用户信息用于侧栏展示；
 * - 根据 ``route.path`` 计算当前激活菜单项。
 */
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { getProfile } from '@/api/auth'

const router = useRouter()
const route = useRoute()
const userInfo = ref(null)

/** 侧栏菜单配置：path 与 router 中保持一致。 */
const menuItems = [
  { path: '/dashboard', label: '工作台', icon: '📊' },
  { path: '/knowledge', label: '知识库管理', icon: '📚' },
  { path: '/chat', label: '智能问答', icon: '💬' },
  { path: '/users', label: '用户管理', icon: '👥' },
  { path: '/kg', label: '知识图谱', icon: '🔗' },
  { path: '/config', label: '系统配置', icon: '⚙️' },
]

/** 当前激活的菜单项 = 当前路由路径。 */
const activeMenu = computed(() => route.path)

/** 路由跳转封装。 */
function navigate(path) {
  router.push(path)
}

onMounted(async () => {
  try {
    userInfo.value = await getProfile()
  } catch {}
})
</script>

<style scoped>
.app-layout { display: flex; min-height: 100vh; }
.sidebar { width: 220px; background: #1a1a2e; color: #fff; flex-shrink: 0; display: flex; flex-direction: column; }
.sidebar .logo { padding: 20px; font-size: 16px; font-weight: 700; border-bottom: 1px solid rgba(255,255,255,.08); display: flex; align-items: center; gap: 8px; }
.sidebar .logo .logo-icon { width: 28px; height: 28px; background: #4a6cf7; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-size: 14px; }
.sidebar .nav { flex: 1; padding: 12px 0; }
.sidebar .nav-item { display: flex; align-items: center; gap: 10px; padding: 12px 20px; cursor: pointer; color: rgba(255,255,255,.6); transition: .15s; font-size: 14px; border-left: 3px solid transparent; }
.sidebar .nav-item:hover { color: #fff; background: rgba(255,255,255,.05); }
.sidebar .nav-item.active { color: #fff; background: rgba(74,108,247,.15); border-left-color: #4a6cf7; }
.sidebar .nav-icon { font-size: 18px; }
.sidebar .user-info { padding: 16px 20px; border-top: 1px solid rgba(255,255,255,.08); display: flex; align-items: center; gap: 10px; font-size: 13px; color: rgba(255,255,255,.7); }
.sidebar .user-info .avatar { width: 32px; height: 32px; border-radius: 50%; background: #4a6cf7; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 14px; }
.main-content { flex: 1; padding: 24px; overflow-y: auto; background: #f0f2f5; }
</style>
