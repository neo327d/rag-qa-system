/**
 * 知识图谱接口封装。
 */
import request from '@/utils/request'

/** 实体/关系统计。 */
export function getKgStats() {
  return request.get('/kg/stats')
}

/** 获取可视化的节点与边数据；``limit`` 控制三元组上限。 */
export function getKgGraph(limit = 80) {
  return request.get('/kg/graph', { params: { limit } })
}

/** 关键词检索相关三元组。 */
export function searchKg(keyword) {
  return request.get('/kg/search', { params: { keyword } })
}

/** 查询指定实体的出边/入边详情。 */
export function getEntityDetail(name) {
  return request.get('/kg/entity-detail', { params: { name } })
}

/** 清空并基于已解析文档重建图谱。 */
export function rebuildKg() {
  return request.post('/kg/rebuild')
}
