<template>
  <div>
    <div class="page-header">
      <h2>知识图谱管理</h2>
      <p>查看和管理知识图谱中的实体与关系</p>
    </div>
    <div class="kg-grid">
      <div class="stat-card"><div class="label">实体总数</div><div class="value">{{ stats.entities }}</div></div>
      <div class="stat-card"><div class="label">关系总数</div><div class="value">{{ stats.relations }}</div></div>
    </div>
    <div style="display:flex;gap:8px;margin-bottom:16px;">
      <el-button type="primary" :loading="rebuilding" @click="handleRebuild">重建图谱</el-button>
      <el-button v-if="!focusedEntity" @click="loadGraph">刷新图谱</el-button>
      <el-button v-if="!focusedEntity" size="small" @click="loadMore">加载更多</el-button>
      <el-button v-else type="warning" @click="showFullGraph">显示全部</el-button>
      <div style="flex:1;"></div>
      <el-input v-model="searchKey" placeholder="搜索实体..." style="width:200px;" clearable @keyup.enter="handleSearch" />
      <el-button @click="handleSearch">搜索</el-button>
    </div>
    <div class="kg-graph-area">
      <h4 style="margin-bottom:12px;">
        <template v-if="focusedEntity">聚焦图谱：<span style="color:#e6a23c;">{{ focusedEntity }}</span></template>
        <template v-else>可视化图谱</template>
      </h4>
      <div v-loading="loading" ref="chartRef" style="width:100%;height:600px;"></div>
      <div v-if="entityDetail" style="margin-top:12px;">
        <div style="background:#fff;border-radius:12px;padding:20px;box-shadow:0 1px 3px rgba(0,0,0,.06);">
          <div style="display:flex;align-items:center;gap:8px;margin-bottom:16px;padding-bottom:12px;border-bottom:2px solid #f0f0f0;">
            <span style="background:#409eff;color:#fff;padding:4px 14px;border-radius:20px;font-size:13px;font-weight:600;">实体</span>
            <span style="font-size:16px;font-weight:600;color:#1d1d1f;">{{ entityDetail.entity }}</span>
          </div>
          <div v-if="entityDetail.outgoing.length" style="margin-bottom:16px;">
            <div style="display:flex;align-items:center;gap:6px;margin-bottom:10px;">
              <span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#409eff;"></span>
              <span style="font-weight:600;font-size:14px;color:#409eff;">出边关系</span>
              <span style="font-size:12px;color:#999;">（作为主体）</span>
            </div>
            <div v-for="(r, i) in entityDetail.outgoing" :key="'out-'+i" style="display:flex;align-items:center;gap:8px;padding:8px 12px;margin-bottom:6px;background:#f8f9ff;border-radius:8px;font-size:13px;">
              <span style="display:inline-block;padding:2px 8px;border-radius:4px;background:#ecf5ff;color:#409eff;font-size:12px;">{{ r.relation }}</span>
              <span style="color:#999;">→</span>
              <span @click="searchEntity(r.target)" style="color:#409eff;cursor:pointer;font-weight:500;">{{ r.target }}</span>
            </div>
          </div>
          <div v-if="entityDetail.incoming.length">
            <div style="display:flex;align-items:center;gap:6px;margin-bottom:10px;">
              <span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#67c23a;"></span>
              <span style="font-weight:600;font-size:14px;color:#67c23a;">入边关系</span>
              <span style="font-size:12px;color:#999;">（作为客体）</span>
            </div>
            <div v-for="(r, i) in entityDetail.incoming" :key="'in-'+i" style="display:flex;align-items:center;gap:8px;padding:8px 12px;margin-bottom:6px;background:#f0f9eb;border-radius:8px;font-size:13px;">
              <span @click="searchEntity(r.source)" style="color:#67c23a;cursor:pointer;font-weight:500;">{{ r.source }}</span>
              <span style="color:#999;">→</span>
              <span style="display:inline-block;padding:2px 8px;border-radius:4px;background:#f0f9eb;color:#67c23a;font-size:12px;">{{ r.relation }}</span>
            </div>
          </div>
          <el-empty v-if="!entityDetail.outgoing.length && !entityDetail.incoming.length" description="该实体没有关联关系" style="padding:20px 0;" />
        </div>
      </div>
      <div v-if="searchResults.length" style="margin-top:12px;padding:16px;background:#fff;border-radius:12px;box-shadow:0 1px 3px rgba(0,0,0,.06);">
        <div style="font-weight:600;margin-bottom:10px;font-size:14px;color:#666;">相关三元组</div>
        <div v-for="(r, i) in searchResults" :key="i" style="display:flex;align-items:center;gap:8px;padding:6px 0;font-size:13px;border-bottom:1px solid #f5f5f5;">
          <span @click="searchEntity(r.subject)" style="color:#409eff;cursor:pointer;">{{ r.subject }}</span>
          <span style="display:inline-block;padding:1px 6px;border-radius:3px;background:#fafafa;color:#999;font-size:11px;border:1px solid #eee;">{{ r.relation }}</span>
          <span style="color:#999;">→</span>
          <span @click="searchEntity(r.object)" style="color:#409eff;cursor:pointer;">{{ r.object }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick, computed } from 'vue'
import { getKgStats, getKgGraph, searchKg, rebuildKg, getEntityDetail } from '@/api/kg'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as echarts from 'echarts'

const stats = ref({ entities: 0, relations: 0 })
const searchKey = ref('')
const searchResults = ref([])
const entityDetail = ref(null)
const focusedEntity = ref('')
const rebuilding = ref(false)
const loading = ref(false)
const chartRef = ref(null)
let chart = null
let fullGraphData = null

onMounted(async () => {
  try { stats.value = await getKgStats() } catch {}
  loadGraph()
})

onBeforeUnmount(() => {
  chart?.dispose()
})

function showFullGraph() {
  focusedEntity.value = ''
  entityDetail.value = null
  if (fullGraphData) {
    renderGraph(fullGraphData.nodes, fullGraphData.edges, '')
  } else {
    loadGraph()
  }
}

async function loadGraph() {
  loading.value = true
  try {
    const res = await getKgGraph()
    fullGraphData = res
    focusedEntity.value = ''
    renderGraph(res.nodes || [], res.edges || [], '')
  } catch {
    ElMessage.error('加载图谱失败')
  } finally {
    loading.value = false
  }
}

async function loadMore() {
  loading.value = true
  try {
    const res = await getKgGraph(500)
    fullGraphData = res
    renderGraph(res.nodes || [], res.edges || [], '')
    ElMessage.success('已加载全部图谱')
  } catch {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

function renderGraph(nodes, edges, focusName) {
  if (!chartRef.value) return
  nextTick(() => {
    chart?.dispose()
    chart = echarts.init(chartRef.value)

    const cats = ['#5470c6','#91cc75','#fac858','#ee6666','#73c0de','#3ba272','#fc8452','#9a60b4']
    const nodeData = nodes.map((n, i) => ({
      id: i, name: n.name, category: i % cats.length,
      symbolSize: n.name === focusName ? 40 : Math.max(22, Math.min(50, 60 - nodes.length * 0.5)),
      itemStyle: {
        color: n.name === focusName ? '#e6a23c' : cats[i % cats.length],
        borderColor: n.name === focusName ? '#d48806' : 'transparent',
        borderWidth: n.name === focusName ? 3 : 0,
        shadowBlur: n.name === focusName ? 10 : 0,
        shadowColor: n.name === focusName ? 'rgba(230,162,60,0.5)' : 'transparent',
      },
    }))

    const edgeData = edges.map(e => ({
      source: e.source,
      target: e.target,
      label: { show: true, formatter: e.label, fontSize: 10, color: '#555' },
      lineStyle: { color: '#bbb', width: 1.5, curveness: 0.3 },
    }))

    const option = {
      tooltip: {
        trigger: 'item',
        formatter: p => p.dataType === 'node' ? p.name : `${p.data.sourceName || p.name} → ${p.data.targetName}<br/>${p.data.label || ''}`,
      },
      series: [{
        type: 'graph',
        layout: focusName ? 'circular' : 'force',
        force: focusName ? undefined : { repulsion: 500, edgeLength: 150, gravity: 0.08, friction: 0.1 },
        circular: focusName ? { rotateLabel: true } : undefined,
        roam: true,
        draggable: true,
        data: nodeData,
        edges: edgeData,
        categories: cats.map(c => ({ itemStyle: { color: c } })),
        focusNodeAdjacency: true,
        label: { show: true, position: 'bottom', fontSize: 11, color: '#333' },
        edgeLabel: { show: true, fontSize: 9, color: '#666' },
        lineStyle: { curveness: 0.3 },
        emphasis: { focus: 'adjacency', lineStyle: { width: 3 } },
      }],
    }

    chart.setOption(option)
    chart.on('click', p => {
      if (p.dataType === 'node' && p.name) {
        searchKey.value = p.name
        handleSearch()
      }
    })

    const resize = () => chart?.resize()
    window.addEventListener('resize', resize)
    chart._resizeHandler = resize
  })
}

function searchEntity(name) {
  searchKey.value = name
  handleSearch()
}

async function handleSearch() {
  if (!searchKey.value) {
    searchResults.value = []
    entityDetail.value = null
    showFullGraph()
    return
  }
  try {
    const [searchRes, detailRes] = await Promise.all([
      searchKg(searchKey.value),
      getEntityDetail(searchKey.value).catch(() => null),
    ])
    searchResults.value = searchRes.results || []
    entityDetail.value = detailRes && (detailRes.outgoing?.length || detailRes.incoming?.length) ? detailRes : null

    if (entityDetail.value) {
      focusedEntity.value = entityDetail.value.entity
      const center = entityDetail.value.entity
      const nodeNames = new Set()
      nodeNames.add(center)
      const subNodes = []
      const subEdges = []
      const nodeIdMap = {}

      function getNodeId(name) {
        if (!(name in nodeIdMap)) {
          nodeIdMap[name] = Object.keys(nodeIdMap).length
          subNodes.push({ name })
        }
        return nodeIdMap[name]
      }

      getNodeId(center)

      for (const r of entityDetail.value.outgoing) {
        const sid = getNodeId(center)
        const tid = getNodeId(r.target)
        subEdges.push({ source: sid, target: tid, label: r.relation, sourceName: center, targetName: r.target })
      }
      for (const r of entityDetail.value.incoming) {
        const sid = getNodeId(r.source)
        const tid = getNodeId(center)
        subEdges.push({ source: sid, target: tid, label: r.relation, sourceName: r.source, targetName: center })
      }

      renderGraph(subNodes, subEdges, center)
    }
  } catch {}
}

async function handleRebuild() {
  await ElMessageBox.confirm('清空图谱后，需等待文档重新解析。确定重建？', '提示')
  rebuilding.value = true
  try {
    await rebuildKg()
    ElMessage.success('图谱已清空')
    stats.value = { entities: 0, relations: 0 }
    chart?.dispose()
    chart = null
    searchResults.value = []
    entityDetail.value = null
  } finally {
    rebuilding.value = false
  }
}
</script>

<style scoped>
.page-header { margin-bottom: 24px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #1d1d1f; }
.page-header p { color: #888; font-size: 13px; margin-top: 4px; }
.kg-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }
.stat-card { background: #fff; border-radius: 12px; padding: 20px; box-shadow: 0 1px 3px rgba(0,0,0,.06); }
.stat-card .label { font-size: 13px; color: #888; }
.stat-card .value { font-size: 28px; font-weight: 700; color: #1d1d1f; margin-top: 4px; }
.kg-graph-area { background: #fff; border-radius: 12px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,.06); }
</style>
