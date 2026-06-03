/**
 * 智能问答相关接口封装。
 */
import request from '@/utils/request'

/** 发送问答请求，返回 ``{id, answer, sources, duration_ms}``。 */
export function sendChat(data) {
  return request.post('/chat', data)
}

/** 分页获取问答历史，支持 ``user_id``/``keyword``/``page``/``size`` 参数。 */
export function getHistory(params) {
  return request.get('/chat/history', { params })
}

/** 对指定问答记录提交反馈。 */
export function feedback(id, data) {
  return request.put(`/chat/${id}/feedback`, data)
}
