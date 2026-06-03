<!--
  智能问答页：左侧主对话 + 右侧历史记录；支持 Markdown 渲染与来源展示。
-->
<template>
  <div>
    <div class="page-header">
      <h2>智能问答</h2>
      <p>基于私有知识库的智能问答</p>
    </div>
    <div class="chat-layout">
      <div class="chat-main">
        <div class="chat-header">💬 新对话</div>
        <div class="chat-messages" ref="msgRef">
          <div v-for="(msg, i) in messages" :key="i"
               class="msg" :class="msg.role">
            <div class="avatar">{{ msg.role === 'bot' ? '🤖' : '你' }}</div>
            <div class="bubble">
              <div v-html="renderMarkdown(msg.content)"></div>
              <div v-if="msg.sources?.length" class="sources">
                📎 来源：
                <a v-for="(src, j) in msg.sources" :key="j" @click="showSource(src)">{{ src.filename }}</a>
              </div>
            </div>
          </div>
          <div v-if="loading" class="msg bot">
            <div class="avatar">🤖</div>
            <div class="bubble thinking">思考中...</div>
          </div>
        </div>
        <div class="chat-input">
          <el-input v-model="question" type="textarea" :rows="2"
                    placeholder="输入您的问题，Ctrl+Enter 发送..."
                    @keydown.ctrl.enter="handleSend" />
          <el-button type="primary" style="height:44px;flex-shrink:0;" :loading="loading" @click="handleSend">
            发送
          </el-button>
        </div>
      </div>
      <div class="chat-sidebar">
        <h4>📋 历史记录</h4>
        <div v-for="h in history" :key="h.id" class="history-item" @click="showHistory(h)">
          <div class="history-title">{{ h.question.slice(0, 20) }}{{ h.question.length > 20 ? '...' : '' }}</div>
          <div class="time">{{ h.created_at?.slice(0, 16) }}</div>
        </div>
        <el-empty v-if="!history.length" description="暂无历史" />
      </div>
    </div>

    <el-dialog v-model="showSourceDialog" title="来源详情" width="600px">
      <div v-for="(src, i) in currentSources" :key="i" style="margin-bottom:12px;padding:8px;background:#f5f6fa;border-radius:8px;">
        <strong>{{ src.filename }}</strong>
        <span v-if="src.page"> · 第 {{ src.page }} 页</span>
        <p style="margin-top:4px;font-size:13px;color:#555;">{{ src.content }}</p>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
/**
 * 问答页逻辑：
 * - ``messages`` 维护当前会话气泡；用户/机器人消息交替追加；
 * - ``handleSend`` 调用后端问答接口，异常时显示兜底提示；
 * - 新消息追加后通过 ``nextTick`` 滚动到底部；
 * - ``marked`` 负责 Markdown 渲染。
 */
import { ref, onMounted, nextTick } from 'vue'
import { sendChat, getHistory } from '@/api/chat'
import { marked } from 'marked'

const question = ref('')
const messages = ref([
  { role: 'bot', content: '您好！我是企业智能助手，请向我提问关于公司制度、产品技术等方面的问题。' },
])
const history = ref([])
const loading = ref(false)
const msgRef = ref(null)
const showSourceDialog = ref(false)
const currentSources = ref([])

/** 发送问题：先把用户消息入栈，再调接口，最后追加机器人回答。 */
async function handleSend() {
  if (!question.value.trim() || loading.value) return
  const q = question.value
  messages.value.push({ role: 'user', content: q })
  question.value = ''
  loading.value = true

  try {
    const res = await sendChat({ question: q })
    messages.value.push({ role: 'bot', content: res.answer, sources: res.sources || [] })
  } catch {
    messages.value.push({ role: 'bot', content: '抱歉，我暂时无法回答这个问题，请稍后再试。' })
  } finally {
    loading.value = false
    nextTick(() => { msgRef.value?.scrollTo({ top: msgRef.value.scrollHeight, behavior: 'smooth' }) })
  }
}

/** Markdown 渲染封装。 */
function renderMarkdown(text) {
  return marked(text || '')
}

/** 点击来源：弹出详情对话框。 */
function showSource(src) {
  currentSources.value = [src]
  showSourceDialog.value = true
}

/** 点击历史记录：把问答内容追加到当前对话。 */
function showHistory(h) {
  messages.value.push({ role: 'user', content: h.question })
  messages.value.push({ role: 'bot', content: h.answer || '', sources: h.sources || [] })
}

onMounted(async () => {
  try {
    history.value = await getHistory({ page: 1, size: 10 }) || []
  } catch {}
})
</script>

<style scoped>
.page-header { margin-bottom: 16px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #1d1d1f; }
.page-header p { color: #888; font-size: 13px; margin-top: 4px; }
.chat-layout { display: flex; gap: 24px; height: calc(100vh - 180px); }
.chat-main { flex: 1; display: flex; flex-direction: column; background: #fff; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,.06); }
.chat-header { padding: 16px 20px; border-bottom: 1px solid #f0f0f0; font-weight: 600; font-size: 15px; }
.chat-messages { flex: 1; overflow-y: auto; padding: 20px; }
.msg { display: flex; gap: 12px; margin-bottom: 20px; max-width: 85%; }
.msg.user { flex-direction: row-reverse; margin-left: auto; }
.msg .bubble { padding: 12px 16px; border-radius: 12px; font-size: 14px; line-height: 1.6; }
.msg.bot .bubble { background: #f5f6fa; color: #1d1d1f; }
.msg.user .bubble { background: #4a6cf7; color: #fff; }
.msg .avatar { width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.msg.bot .avatar { background: #eef2ff; color: #4a6cf7; }
.msg.user .avatar { background: #1a1a2e; color: #fff; }
.msg .sources { margin-top: 8px; padding-top: 8px; border-top: 1px solid #e8e8e8; font-size: 12px; color: #888; }
.msg .sources a { color: #4a6cf7; text-decoration: none; margin-right: 8px; cursor: pointer; }
.msg .sources a:hover { text-decoration: underline; }
.thinking { color: #999; }
.chat-input { padding: 16px 20px; border-top: 1px solid #f0f0f0; display: flex; gap: 12px; align-items: flex-end; }
.chat-input .el-textarea { flex: 1; }
.chat-sidebar { width: 260px; background: #fff; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,.06); padding: 16px; overflow-y: auto; }
.chat-sidebar h4 { font-size: 14px; margin-bottom: 12px; color: #888; text-transform: uppercase; letter-spacing: 1px; }
.history-item { padding: 10px 12px; border-radius: 8px; cursor: pointer; font-size: 13px; color: #555; margin-bottom: 4px; }
.history-item:hover { background: #f5f6fa; }
.history-item .time { font-size: 11px; color: #aaa; margin-top: 2px; }
.history-title { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
</style>
