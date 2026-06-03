<template>
  <div>
    <div class="page-header">
      <h2>系统配置</h2>
      <p>配置大模型参数、检索参数与数据库连接</p>
    </div>
    <div class="config-form">
      <h4 style="margin-bottom:12px;">🤖 大模型参数</h4>
      <div class="form-row" v-for="item in llmConfigs" :key="item.key">
        <div class="label">{{ item.label }}</div>
        <div class="control">
          <el-input v-model="item.value" v-if="item.key === 'llm.model'" />
          <el-slider v-else v-model="item.sliderValue" :min="item.min" :max="item.max" :step="item.step" style="width:240px;" @change="v => item.value = String(v)" />
        </div>
        <div class="desc">{{ item.desc }}</div>
      </div>

      <h4 style="margin:20px 0 12px;">🔍 检索参数</h4>
      <div class="form-row" v-for="item in retrievalConfigs" :key="item.key">
        <div class="label">{{ item.label }}</div>
        <div class="control">
          <el-slider v-model="item.sliderValue" :min="item.min" :max="item.max" :step="item.step" style="width:240px;" @change="v => item.value = String(v)" />
        </div>
        <div class="desc">{{ item.desc }}</div>
      </div>

      <h4 style="margin:20px 0 12px;">🗄️ 数据库连接</h4>
      <div class="form-row" v-for="item in dbConfigs" :key="item.key">
        <div class="label">{{ item.label }}</div>
        <div class="control"><el-input v-model="item.value" /></div>
      </div>

      <div style="margin-top:24px;">
        <el-button type="primary" :loading="saving" @click="handleSave">保存配置</el-button>
        <el-button @click="loadConfig">恢复初始</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getConfig, updateConfig } from '@/api/config'
import { ElMessage } from 'element-plus'

const configs = ref([])
const saving = ref(false)
const llmConfigs = reactive([])
const retrievalConfigs = reactive([])
const dbConfigs = reactive([])

async function loadConfig() {
  try {
    configs.value = await getConfig() || []
    llmConfigs.length = 0
    retrievalConfigs.length = 0
    dbConfigs.length = 0
    for (const c of configs.value) {
      const item = { key: c.config_key, value: c.config_value, desc: c.description }
      if (['llm.temperature', 'llm.max_tokens', 'llm.top_p'].includes(c.config_key)) {
        item.label = { 'llm.temperature': 'Temperature', 'llm.max_tokens': 'Max Tokens', 'llm.top_p': 'Top-P' }[c.config_key]
        item.sliderValue = parseFloat(c.config_value)
        if (c.config_key === 'llm.temperature') { item.min = 0; item.max = 2; item.step = 0.1 }
        else if (c.config_key === 'llm.max_tokens') { item.min = 64; item.max = 8192; item.step = 64 }
        else { item.min = 0; item.max = 1; item.step = 0.05 }
        llmConfigs.push(item)
      } else if (['retrieval.top_k', 'retrieval.threshold'].includes(c.config_key)) {
        item.label = { 'retrieval.top_k': '向量检索 Top-K', 'retrieval.threshold': '相似度阈值' }[c.config_key]
        item.sliderValue = parseFloat(c.config_value)
        if (c.config_key === 'retrieval.top_k') { item.min = 1; item.max = 50; item.step = 1 }
        else { item.min = 0; item.max = 1; item.step = 0.05 }
        retrievalConfigs.push(item)
      } else if (c.config_key.startsWith('chroma.') || c.config_key.startsWith('neo4j.')) {
        item.label = { 'chroma.host': 'ChromaDB 地址', 'chroma.port': 'ChromaDB 端口',
                       'neo4j.uri': 'Neo4j URI', 'neo4j.user': 'Neo4j 用户名', 'neo4j.password': 'Neo4j 密码' }[c.config_key] || c.config_key
        dbConfigs.push(item)
      }
    }
  } catch {}
}

async function handleSave() {
  saving.value = true
  try {
    const all = [...llmConfigs, ...retrievalConfigs, ...dbConfigs]
    for (const item of all) {
      await updateConfig(item.key, item.sliderValue !== undefined ? String(item.sliderValue) : item.value)
    }
    ElMessage.success('配置已保存')
  } finally {
    saving.value = false
  }
}

onMounted(loadConfig)
</script>

<style scoped>
.page-header { margin-bottom: 24px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #1d1d1f; }
.page-header p { color: #888; font-size: 13px; margin-top: 4px; }
.config-form { background: #fff; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,.06); max-width: 680px; }
.form-row { display: flex; align-items: center; padding: 12px 0; border-bottom: 1px solid #f5f5f5; }
.form-row:last-child { border-bottom: none; }
.form-row .label { width: 140px; font-size: 13px; color: #555; flex-shrink: 0; }
.form-row .control { flex: 1; }
.form-row .desc { font-size: 12px; color: #aaa; margin-left: 12px; }
</style>
