import { WS_BASE_URL } from './config.js'
import { clearAuth, getToken } from './auth-store.js'

let connected = false
let kicked = false
let connectingPromise = null
let socketListenerReady = false
let activeToken = ''
let connectingToken = ''
let pendingResolve = null
let pendingReject = null
const socketMessageListeners = []

export function connectChatSocket() {
  const token = getToken()
  if (!token) {
    return Promise.reject(new Error('请先登录'))
  }

  if (connected && activeToken === token) {
    return Promise.resolve()
  }
  if (connectingPromise && connectingToken === token) {
    return connectingPromise
  }
  if (connected || connectingPromise) {
    closeChatSocket()
  }

  registerSocketEventListeners()
  connectingToken = token

  connectingPromise = new Promise((resolve, reject) => {
    pendingResolve = resolve
    pendingReject = reject
    uni.connectSocket({
      url: `${WS_BASE_URL}?token=${encodeURIComponent(token)}`,
      success: () => {}
    })
  })

  return connectingPromise
}

export function sendSocketMessage(message) {
  return connectChatSocket().then(() => new Promise((resolve, reject) => {
    uni.sendSocketMessage({
      data: JSON.stringify(message),
      success: resolve,
      fail: () => reject(new Error('消息发送失败'))
    })
  }))
}

export function addSocketMessageListener(listener) {
  if (typeof listener !== 'function') {
    return () => {}
  }
  socketMessageListeners.push(listener)
  return () => {
    const index = socketMessageListeners.indexOf(listener)
    if (index >= 0) {
      socketMessageListeners.splice(index, 1)
    }
  }
}

export function closeChatSocket() {
  const reject = pendingReject
  connected = false
  activeToken = ''
  connectingToken = ''
  connectingPromise = null
  pendingResolve = null
  pendingReject = null
  if (reject) {
    reject(new Error('聊天连接已关闭'))
  }
  uni.closeSocket()
}

function registerSocketEventListeners() {
  if (socketListenerReady) return
  socketListenerReady = true
  uni.onSocketOpen(() => {
    connected = true
    activeToken = connectingToken || getToken()
    connectingToken = ''
    connectingPromise = null
    kicked = false
    const resolve = pendingResolve
    pendingResolve = null
    pendingReject = null
    if (resolve) resolve()
  })

  uni.onSocketError(() => {
    connected = false
    activeToken = ''
    connectingToken = ''
    connectingPromise = null
    const reject = pendingReject
    pendingResolve = null
    pendingReject = null
    if (reject) reject(new Error('聊天连接失败'))
  })

  uni.onSocketClose(() => {
    connected = false
    activeToken = ''
    connectingToken = ''
    connectingPromise = null
    pendingResolve = null
    pendingReject = null
  })

  uni.onSocketMessage(({ data }) => {
    let payload = null
    try {
      payload = typeof data === 'string' ? JSON.parse(data) : data
      if (payload && payload.type === 'auth:kicked') {
        handleKicked(payload.data)
      }
    } catch (error) {
      return
    }
    socketMessageListeners.slice().forEach(listener => {
      try {
        listener(payload, data)
      } catch (error) {
      }
    })
  })
}

function handleKicked(data = {}) {
  const message = data && data.message
  const kickedToken = data && data.token
  const currentToken = getToken()
  if (!kickedToken || !currentToken || kickedToken !== currentToken) {
    return
  }
  if (kicked) return
  kicked = true
  connected = false
  activeToken = ''
  connectingToken = ''
  clearAuth()
  uni.showModal({
    title: '登录已下线',
    content: message || '账号已在其他设备登录，当前登录已下线',
    showCancel: false,
    success: () => {
      uni.reLaunch({ url: '/pages/index/index' })
    }
  })
}
