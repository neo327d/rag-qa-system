/**
 * 工作台统计接口封装。
 */
import request from '@/utils/request'

/** 总体指标（文档数、Chunk 数、问答数、解析成功率等）。 */
export function getStats() {
  return request.get('/dashboard/stats')
}

/** 近 7 天每日问答数量。 */
export function getQaTrend() {
  return request.get('/dashboard/trends/qa')
}

/** 近 7 天每日新增文档数量。 */
export function getDocTrend() {
  return request.get('/dashboard/trends/docs')
}
