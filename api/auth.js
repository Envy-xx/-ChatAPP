import { request } from '../utils/request.js'

export function loginApi(data) {
  return request({
    url: '/auth/login',
    method: 'POST',
    data,
    auth: false
  })
}

export function sendAuthSmsCodeApi(data) {
  return request({
    url: '/auth/sms/code',
    method: 'POST',
    data,
    auth: false
  })
}

export function phoneLoginApi(data) {
  return request({
    url: '/auth/phone-login',
    method: 'POST',
    data,
    auth: false
  })
}

export function resetPasswordApi(data) {
  return request({
    url: '/auth/reset-password',
    method: 'POST',
    data,
    auth: false
  })
}

export function registerApi(data) {
  return request({
    url: '/auth/register',
    method: 'POST',
    data,
    auth: false
  })
}

export function logoutApi() {
  return request({
    url: '/auth/logout',
    method: 'POST'
  })
}
