<!--
  工作台页：顶部 4 个统计卡片 + 底部两个 ECharts 趋势图。
-->
<template>
  <div>
    <div class="page-header">
      <h2>工作台</h2>
      <p>系统运行概览</p>
    </div>
    <div class="stat-grid">
      <div class="stat-card" v-for="stat in stats" :key="stat.label">
        <div class="label">{{ stat.label }}</div>
        <div class="value">{{ stat.value }}</div>
        <div v-if="stat.trend" class="trend" :class="stat.trendColor">{{ stat.trend }}</div>
      </div>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
      <div class="chart-box">
        <h4>近 7 日问答趋势</h4>
        <div ref="qaChartRef" style="height:200px;"></div>
      </div>
      <div class="chart-box">
        <h4>近 7 日文档上传趋势</h4>
        <div ref="docChartRef" style="height:200px;"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
/**
 * 工作台逻辑：
 * - ``onMounted`` 中并行拉取 stats 与两条趋势数据；
 * - 使用 ``nextTick`` 等 DOM 渲染后再初始化 ECharts。
 */
import { ref, onMounted, nextTick } from 'vue'
import { getStats, getQaTrend, getDocTrend } from '@/api/dashboard'
import * as echarts from 'echarts'

const stats = ref([])
const qaChartRef = ref(null)
const docChartRef = ref(null)

onMounted(async () => {
  try {
    const s = await getStats()
    stats.value = [
      { label: '总文档数', value: s.total_docs, trend: '累计', trendColor: '' },
      { label: '总 Chunk 数', value: s.total_chunks, trend: '累计', trendColor: '' },
      { label: '总问答次数', value: s.total_qa, trend: `今日 +${s.today_qa}`, trendColor: 'up' },
      { label: '解析成功率', value: `${s.parse_success_rate}%`, trend: '近 7 天', trendColor: '' },
    ]

    const [qaData, docData] = await Promise.all([getQaTrend(), getDocTrend()])
    nextTick(() => {
      renderChart(qaChartRef.value, qaData, '#4a6cf7', '问答次数')
      renderChart(docChartRef.value, docData, '#34c759', '上传数量')
    })
  } catch {}
})

/** 通用柱状图渲染。 */
function renderChart(el, data, color, name) {
  if (!el) return
  const chart = echarts.init(el)
  chart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
    xAxis: { type: 'category', data: data.map(d => d.date) },
    yAxis: { type: 'value', minInterval: 1 },
    series: [{
      name,
      type: 'bar',
      data: data.map(d => d.count),
      itemStyle: { color, borderRadius: [4, 4, 0, 0] },
    }],
  })
}
</script>

<style scoped>
.page-header { margin-bottom: 24px; }
.page-header h2 { font-size: 20px; font-weight: 600; color: #1d1d1f; }
.page-header p { color: #888; font-size: 13px; margin-top: 4px; }
.stat-grid { display: grid; grid-template-columns: repeat(4,1fr); gap: 16px; margin-bottom: 24px; }
.stat-card { background: #fff; border-radius: 12px; padding: 20px; box-shadow: 0 1px 3px rgba(0,0,0,.06); }
.stat-card .label { font-size: 13px; color: #888; }
.stat-card .value { font-size: 28px; font-weight: 700; color: #1d1d1f; margin-top: 4px; }
.stat-card .trend { font-size: 12px; color: #888; margin-top: 4px; }
.stat-card .trend.up { color: #34c759; }
.chart-box { background: #fff; border-radius: 12px; padding: 16px; box-shadow: 0 1px 3px rgba(0,0,0,.06); }
.chart-box h4 { font-size: 14px; margin-bottom: 12px; color: #333; }
</style>
