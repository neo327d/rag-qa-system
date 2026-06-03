/**
 * 用户管理接口封装。
 */
import request from '@/utils/request'

/** 获取全量用户列表（仅管理员）。 */
export function getUsers() {
  return request.get('/users')
}

/** 启停指定用户：``status=1`` 启用，``0`` 禁用。 */
export function setUserStatus(id, status) {
  return request.put(`/users/${id}/status?status=${status}`)
}
