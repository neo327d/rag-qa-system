/**
 * 知识库文档与分类接口封装。
 */
import request from '@/utils/request'

/** 获取文档列表，支持 ``status``/``category_id``/``keyword`` 过滤。 */
export function getDocuments(params) {
  return request.get('/documents', { params })
}

/** 上传文档（multipart/form-data）。 */
export function uploadDocument(formData) {
  return request.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

/** 逻辑删除指定文档。 */
export function deleteDocument(id) {
  return request.delete(`/documents/${id}`)
}

/** 重新解析指定文档。 */
export function reparseDocument(id) {
  return request.post(`/documents/${id}/reparse`)
}

/** 获取文档分类列表。 */
export function getCategories() {
  return request.get('/documents/categories')
}

/** 新建文档分类。 */
export function createCategory(data) {
  return request.post('/documents/categories', data)
}
