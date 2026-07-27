const TOKEN_KEY = 'token'
const USER_KEY = 'user'

function useSessionStorage() {
  return typeof window !== 'undefined' && window.sessionStorage
}

function getValue(key) {
  if (useSessionStorage()) {
    const value = window.sessionStorage.getItem(key)
    if (!value) return null
    try {
      return JSON.parse(value)
    } catch (error) {
      return value
    }
  }
  return uni.getStorageSync(key)
}

function setValue(key, value) {
  if (useSessionStorage()) {
    window.sessionStorage.setItem(key, JSON.stringify(value))
    return
  }
  uni.setStorageSync(key, value)
}

function removeValue(key) {
  if (useSessionStorage()) {
    window.sessionStorage.removeItem(key)
    return
  }
  uni.removeStorageSync(key)
}

export function getToken() {
  return getValue(TOKEN_KEY) || ''
}

export function setToken(token) {
  setValue(TOKEN_KEY, token)
}

export function removeToken() {
  removeValue(TOKEN_KEY)
}

export function getUser() {
  return getValue(USER_KEY) || null
}

export function setUser(user) {
  setValue(USER_KEY, user)
}

export function removeUser() {
  removeValue(USER_KEY)
}

export function clearAuth() {
  removeToken()
  removeUser()
}
