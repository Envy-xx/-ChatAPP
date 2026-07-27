import { request } from '../utils/request.js'

export function listConversationsApi() {
  return request({
    url: '/conversations'
  })
}

export function createGroupConversationApi(data) {
  return request({
    url: '/conversations/groups',
    method: 'POST',
    data
  })
}

export function updateGroupConversationApi(conversationId, data) {
  return request({
    url: `/conversations/groups/${encodeURIComponent(conversationId)}`,
    method: 'PUT',
    data
  })
}

export function updateGroupMemberProfileApi(conversationId, data) {
  return request({
    url: `/conversations/groups/${encodeURIComponent(conversationId)}/member-profile`,
    method: 'PUT',
    data
  })
}

export function inviteGroupMembersApi(conversationId, memberIds) {
  return request({
    url: `/conversations/groups/${encodeURIComponent(conversationId)}/invitations`,
    method: 'POST',
    data: { memberIds }
  })
}

export function listGroupInvitationsApi() {
  return request({
    url: '/conversations/group-invitations'
  })
}

export function acceptGroupInvitationApi(invitationId) {
  return request({
    url: `/conversations/group-invitations/${encodeURIComponent(invitationId)}/accept`,
    method: 'POST'
  })
}

export function approveGroupInvitationApi(invitationId) {
  return request({
    url: `/conversations/group-invitations/${encodeURIComponent(invitationId)}/approve`,
    method: 'POST'
  })
}

export function rejectGroupInvitationApi(invitationId) {
  return request({
    url: `/conversations/group-invitations/${encodeURIComponent(invitationId)}/reject`,
    method: 'POST'
  })
}
