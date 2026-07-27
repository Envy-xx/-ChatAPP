import { HTTP_BASE_URL } from './config.js'
import { clearAuth, getToken } from './auth-store.js'

export function request(options) {
  const token = getToken()
  const needAuth = options.auth !== false
  const header = {
    'Content-Type': 'application/json',
    ...(options.header || {})
  }

  if (needAuth && !token) {
    uni.showToast({ title: '请先登录', icon: 'none' })
    setTimeout(() => {
      uni.reLaunch({ url: '/pages/index/index' })
    }, 300)
    return Promise.reject(new Error('请先登录'))
  }

  if (token) {
    header.Authorization = `Bearer ${token}`
  }

  return new Promise((resolve, reject) => {
    uni.request({
      url: `${HTTP_BASE_URL}${options.url}`,
      method: options.method || 'GET',
      data: options.data || {},
      header,
      success: (response) => {
        const body = response.data || {}
        if (response.statusCode < 200 || response.statusCode >= 300) {
          reject(new Error(body.message || '网络请求失败'))
          return
        }
        if (body.code !== 0) {
          if (body.message === '请先登录'
              || body.message === '登录已失效，请重新登录'
              || body.message === '账号已在其他设备登录，请重新登录') {
            clearAuth()
            uni.reLaunch({ url: '/pages/index/index' })
          }
          reject(new Error(body.message || '操作失败'))
          return
        }
        resolve(body.data)
      },
      fail: () => {
        reject(new Error('无法连接服务器，请确认后端已启动且手机和电脑在同一网络'))
      }
    })
  })
}
