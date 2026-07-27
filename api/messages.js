import { request } from '../utils/request.js'

export function getMessageHistoryApi(params) {
  const query = Object.keys(params)
    .filter(key => params[key] !== undefined && params[key] !== null && params[key] !== '')
    .map(key => `${encodeURIComponent(key)}=${encodeURIComponent(params[key])}`)
    .join('&')
  return request({
    url: `/messages/history?${query}`
  })
}

export function markMessageReadApi(conversationId) {
  return request({
    url: `/messages/read?conversationId=${encodeURIComponent(conversationId)}`,
    method: 'POST'
  })
}
