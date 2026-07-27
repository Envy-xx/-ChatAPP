package com.chatapp.service;

import com.chatapp.dto.ConversationResponse;
import com.chatapp.dto.CreateGroupRequest;
import com.chatapp.dto.GroupInvitationResponse;
import com.chatapp.dto.InviteGroupMembersRequest;
import com.chatapp.dto.UpdateGroupMemberProfileRequest;
import com.chatapp.dto.UpdateGroupRequest;

import java.util.List;

public interface ConversationService {

    List<ConversationResponse> listConversations(Long userId);

    ConversationResponse createGroup(Long userId, CreateGroupRequest request);

    List<GroupInvitationResponse> listPendingGroupInvitations(Long userId);

    ConversationResponse acceptGroupInvitation(Long userId, Long invitationId);

    ConversationResponse approveGroupInvitation(Long userId, Long invitationId);

    void rejectGroupInvitation(Long userId, Long invitationId);

    ConversationResponse updateGroup(Long userId, Long conversationId, UpdateGroupRequest request);

    ConversationResponse updateGroupMemberProfile(Long userId, Long conversationId, UpdateGroupMemberProfileRequest request);

    void inviteGroupMembers(Long userId, Long conversationId, InviteGroupMembersRequest request);
}
