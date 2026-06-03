<!--
  登录页：用户名/密码 + 角色（视觉占位），登录成功保存 token 后跳转首页。
-->
<template>
  <div class="login-page">
    <div class="login-card">
      <h1>企业智能问答系统</h1>
      <p class="sub">基于 RAG 架构的私有知识库问答平台</p>
      <el-form label-position="top" @submit.prevent="handleLogin">
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="large" native-type="submit" :loading="loading" style="width:100%">
            登 录
          </el-button>
        </el-form-item>
      </el-form>
      <div style="text-align:center;">
        <el-radio-group v-model="form.role" size="small">
          <el-radio value="admin">管理员</el-radio>
          <el-radio value="user">普通用户</el-radio>
        </el-radio-group>
      </div>
    </div>
  </div>
</template>

<script setup>
/**
 * 登录页逻辑：
 * - 默认填充 admin/123456 便于体验；
 * - 调用 /auth/login，拿到 access_token 写入 localStorage；
 * - 跳转到首页（LayoutPage 容器）。
 */
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { login } from '@/api/auth'
import { ElMessage } from 'element-plus'

const router = useRouter()
const loading = ref(false)
const form = reactive({
  username: 'admin',
  password: '123456',
  role: 'admin',
})

/** 提交登录：成功后保存 token 并跳转首页。 */
async function handleLogin() {
  loading.value = true
  try {
    const res = await login({ username: form.username, password: form.password })
    localStorage.setItem('token', res.access_token)
    ElMessage.success('登录成功')
    router.push('/')
  } catch {
    // 已由拦截器处理
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
}
.login-card {
  width: 420px;
  background: #fff;
  border-radius: 16px;
  padding: 40px;
  box-shadow: 0 20px 60px rgba(0,0,0,.3);
}
.login-card h1 { font-size: 24px; text-align: center; margin-bottom: 8px; }
.login-card .sub { text-align: center; color: #888; margin-bottom: 32px; font-size: 14px; }
</style>
