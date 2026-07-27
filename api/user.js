import { request } from '../utils/request.js'

export function getCurrentUserApi() {
  return request({
    url: '/users/me'
  })
}

export function updateCurrentUserApi(data) {
  return request({
    url: '/users/me',
    method: 'PUT',
    data
  })
}

export function sendBindPhoneCodeApi(phone) {
  return request({
    url: '/users/me/phone/code',
    method: 'POST',
    data: { phone }
  })
}

export function verifyCurrentPhoneCodeApi(code) {
  return request({
    url: '/users/me/phone/current/verify',
    method: 'POST',
    data: { code }
  })
}

export function sendNewPhoneCodeApi(phone) {
  return request({
    url: '/users/me/phone/new-code',
    method: 'POST',
    data: { phone }
  })
}

export function bindPhoneApi(data) {
  return request({
    url: '/users/me/phone',
    method: 'PUT',
    data
  })
}
