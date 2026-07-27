import { HTTP_BASE_URL } from '../utils/config.js'
import { getToken } from '../utils/auth-store.js'

export function uploadImageApi(filePath) {
  return uploadFileApi(filePath, 'image')
}

export function uploadFileApi(filePath, fileType = 'file') {
  const token = getToken()
  if (!token) {
    return Promise.reject(new Error('请先登录'))
  }

  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: `${HTTP_BASE_URL}/upload/file`,
      filePath,
      name: 'file',
      formData: {
        fileType
      },
      header: {
        Authorization: `Bearer ${token}`
      },
      success: (response) => {
        let body = {}
        try {
          body = typeof response.data === 'string' ? JSON.parse(response.data) : response.data
        } catch (error) {
          reject(new Error('上传响应解析失败'))
          return
        }
        if (body.code !== 0) {
          reject(new Error(body.message || '文件上传失败'))
          return
        }
        resolve(body.data)
      },
      fail: () => {
        reject(new Error('文件上传失败，请确认后端服务可访问'))
      }
    })
  })
}
