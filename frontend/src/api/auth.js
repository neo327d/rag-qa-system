/**
 * 认证相关接口封装。
 */
import request from '@/utils/request'

/** 登录，返回 ``{access_token, token_type}``。 */
export function login(data) {
  return request.post('/auth/login', data)
}

/** 注册账号并自动登录。 */
export function register(data) {
  return request.post('/auth/register', data)
}

/** 获取当前登录用户资料。 */
export function getProfile() {
  return request.get('/users/me')
}
