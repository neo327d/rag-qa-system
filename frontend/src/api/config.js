/**
 * 系统配置接口封装。
 */
import request from '@/utils/request'

/** 获取全部配置项（仅管理员）。 */
export function getConfig() {
  return request.get('/config')
}

/** 更新指定 key 的配置值。 */
export function updateConfig(configKey, configValue) {
  return request.put('/config', { config_key: configKey, config_value: configValue })
}
