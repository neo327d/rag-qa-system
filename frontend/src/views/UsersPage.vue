<template>
  <div>
    <div class="page-header">
      <h2>用户管理</h2>
      <p>管理系统用户与权限</p>
    </div>
    <div class="kb-toolbar">
      <el-button type="primary">👤 新增用户</el-button>
      <el-input v-model="searchKey" placeholder="搜索用户名..." style="width:200px;" clearable />
    </div>
    <div class="user-table">
      <el-table :data="users" stripe style="width:100%">
        <el-table-column prop="username" label="用户名" />
        <el-table-column label="角色">
          <template #default="{ row }">
            <el-tag :type="row.role === 'admin' ? 'primary' : 'success'" size="small">
              {{ row.role === 'admin' ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">{{ row.created_at?.slice(0, 10) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="180">
          <template #default="{ row }">
            <el-button size="small" text @click="toggleStatus(row)">
              {{ row.status === 1 ? '禁用' : '启用' }}
            </el-button>
            <el-button size="small" text>重置密码</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getUsers, setUserStatus } from '@/api/user'
import { ElMessage } from 'element-plus'

const users = ref([])
const searchKey = ref('')

async function loadUsers() {
  users.value = await getUsers() || []
}
onMounted(loadUsers)

async function toggleStatus(row) {
  const newStatus = row.status === 1 ? 0 : 1
  await setUserStatus(row.id, newStatus)
  row.status = newStatus
  ElMessage.success(newStatus === 1 ? '已启用' : '已禁用')
}
</script>

<style scoped>
.page-header { margin-bottom: 24px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #1d1d1f; }
.page-header p { color: #888; font-size: 13px; margin-top: 4px; }
.kb-toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.user-table { background: #fff; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,.06); padding: 8px; }
</style>
