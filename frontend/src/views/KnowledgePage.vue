<!--
  知识库管理页：文档列表、上传、删除、重新解析、分类维护。
-->
<template>
  <div>
    <div class="page-header">
      <h2>知识库管理</h2>
      <p>管理企业私有文档</p>
    </div>
    <div class="kb-toolbar">
      <div style="display:flex;gap:8px;">
        <el-button type="primary" @click="showUpload = true">📄 上传文档</el-button>
        <el-button @click="showNewCat = true">新建分类</el-button>
      </div>
      <div style="display:flex;gap:8px;">
        <el-input v-model="searchKey" placeholder="搜索文档..." style="width:220px;" clearable />
        <el-select v-model="filterCategory" placeholder="全部分类" style="width:130px;" clearable>
          <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
        </el-select>
      </div>
    </div>

    <div class="kb-list">
      <div v-for="doc in documents" :key="doc.id" class="kb-item">
        <div class="icon-wrap">{{ doc.file_type === 'pdf' ? '📕' : '📘' }}</div>
        <div class="info">
          <div class="name">{{ doc.filename }}</div>
          <div class="meta">{{ doc.category_name || '未分类' }} · {{ (doc.file_size / 1024 / 1024).toFixed(1) }} MB · {{ doc.created_at.slice(0,10) }} · {{ doc.chunk_count }} Chunks</div>
        </div>
        <el-tag :type="statusType(doc.status)" size="small" style="margin-right:12px;">{{ statusLabel(doc.status) }}</el-tag>
        <div class="actions">
          <el-button size="small" text @click="handleDelete(doc.id)">删除</el-button>
          <el-button size="small" text :disabled="doc.status === 'processing'" @click="handleReparse(doc.id)">重新解析</el-button>
        </div>
      </div>
      <el-empty v-if="!documents.length" description="暂无文档" />
    </div>

    <el-dialog v-model="showUpload" title="上传文档" width="500px">
      <el-upload drag :auto-upload="false" :on-change="handleFileChange" accept=".pdf,.docx">
        <el-icon style="font-size:48px;color:#4a6cf7;">📁</el-icon>
        <div style="margin-top:8px;">拖拽文件到此处，或点击上传</div>
        <template #tip><div style="font-size:12px;color:#888;">仅支持 PDF、DOCX 格式</div></template>
      </el-upload>
      <template #footer>
        <el-button @click="showUpload = false">取消</el-button>
        <el-button type="primary" :loading="uploading" @click="confirmUpload">确认上传</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showNewCat" title="新建分类" width="400px">
      <el-form :model="catForm">
        <el-form-item label="分类名称">
          <el-input v-model="catForm.name" placeholder="请输入分类名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showNewCat = false">取消</el-button>
        <el-button type="primary" @click="handleCreateCat">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 知识库管理逻辑：
 * - 顶部筛选条件变化时通过 ``watch`` 重新拉取文档列表；
 * - 上传走 FormData，确认后由后端异步解析；
 * - 解析状态通过 tag 颜色区分。
 */
import { ref, onMounted, watch } from 'vue'
import { getDocuments, uploadDocument, deleteDocument, reparseDocument, getCategories, createCategory } from '@/api/document'
import { ElMessage, ElMessageBox } from 'element-plus'

const documents = ref([])
const categories = ref([])
const showUpload = ref(false)
const showNewCat = ref(false)
const uploading = ref(false)
const searchKey = ref('')
const filterCategory = ref(null)
const selectedFile = ref(null)
const catForm = ref({ name: '' })

/** 按筛选条件加载文档与分类。 */
async function loadData() {
  const params = {}
  if (filterCategory.value) params.category_id = filterCategory.value
  if (searchKey.value) params.keyword = searchKey.value
  documents.value = await getDocuments(params) || []
  categories.value = await getCategories() || []
}
onMounted(loadData)
watch(filterCategory, loadData)
watch(searchKey, loadData)

/** el-upload 选中文件后暂存 ``raw``。 */
function handleFileChange(file) {
  selectedFile.value = file.raw
}

/** 提交上传：使用 FormData 提交二进制文件。 */
async function confirmUpload() {
  if (!selectedFile.value) return
  uploading.value = true
  try {
    const fd = new FormData()
    fd.append('file', selectedFile.value)
    if (filterCategory.value) fd.append('category_id', filterCategory.value)
    await uploadDocument(fd)
    ElMessage.success('上传成功，后台解析中')
    showUpload.value = false
    loadData()
  } finally {
    uploading.value = false
  }
}

/** 删除确认后调用接口。 */
async function handleDelete(id) {
  await ElMessageBox.confirm('确定删除该文档？', '提示')
  await deleteDocument(id)
  ElMessage.success('已删除')
  loadData()
}

/** 触发重新解析，状态会先回到 pending。 */
async function handleReparse(id) {
  await reparseDocument(id)
  ElMessage.success('已重新解析')
  loadData()
}

/** 新建分类。 */
async function handleCreateCat() {
  if (!catForm.value.name) return
  await createCategory(catForm.value)
  catForm.value = { name: '' }
  showNewCat.value = false
  loadData()
}

/** 解析状态 -> Element Plus tag 类型映射。 */
function statusType(s) { return { pending: 'info', processing: 'warning', done: 'success', failed: 'danger' }[s] || 'info' }
/** 解析状态 -> 中文标签。 */
function statusLabel(s) { return { pending: '待解析', processing: '解析中', done: '已完成', failed: '失败' }[s] || s }
</script>

<style scoped>
.page-header { margin-bottom: 24px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #1d1d1f; }
.page-header p { color: #888; font-size: 13px; margin-top: 4px; }
.kb-toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; flex-wrap: wrap; gap: 12px; }
.kb-list { background: #fff; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,.06); }
.kb-item { display: flex; align-items: center; padding: 16px 20px; border-bottom: 1px solid #f0f0f0; }
.kb-item:last-child { border-bottom: none; }
.icon-wrap { width: 40px; height: 40px; border-radius: 8px; background: #eef2ff; display: flex; align-items: center; justify-content: center; margin-right: 14px; font-size: 18px; }
.info { flex: 1; }
.info .name { font-weight: 500; font-size: 14px; }
.info .meta { font-size: 12px; color: #888; margin-top: 2px; }
.actions { display: flex; gap: 8px; }
</style>
