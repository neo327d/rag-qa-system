/**
 * Axios 统一封装。
 *
 * - baseURL: ``/api/v1``，由 Vite 代理至后端 8000 端口。
 * - 请求拦截：自动附加 ``Authorization: Bearer <token>``。
 * - 响应拦截：401 时清空 token 并跳转登录；统一通过 ElMessage 报错。
 */
import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
})

/** 请求拦截器：注入 JWT。 */
request.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

/** 响应拦截器：直接返回 ``data``，统一处理 401 与错误提示。 */
request.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    ElMessage.error(error.response?.data?.detail || '请求失败')
    return Promise.reject(error)
  },
)

export default request
