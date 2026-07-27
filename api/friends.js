import { request } from '../utils/request.js'

export function listFriendsApi() {
  return request({
    url: '/friends'
  })
}

export function searchUserApi(keyword) {
  return request({
    url: `/friends/search?keyword=${encodeURIComponent(keyword)}`
  })
}

export function addFriendApi(friendId) {
  return request({
    url: '/friends',
    method: 'POST',
    data: { friendId }
  })
}

export function listFriendRequestsApi() {
  return request({
    url: '/friends/requests'
  })
}

export function acceptFriendRequestApi(requestId) {
  return request({
    url: `/friends/requests/${encodeURIComponent(requestId)}/accept`,
    method: 'POST'
  })
}

export function rejectFriendRequestApi(requestId) {
  return request({
    url: `/friends/requests/${encodeURIComponent(requestId)}/reject`,
    method: 'POST'
  })
}

export function deleteFriendApi(friendId) {
  return request({
    url: `/friends/${friendId}`,
    method: 'DELETE'
  })
}
