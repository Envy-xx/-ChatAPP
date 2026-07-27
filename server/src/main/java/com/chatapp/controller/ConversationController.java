package com.chatapp.controller;

import com.chatapp.common.BusinessException;
import com.chatapp.common.Result;
import com.chatapp.common.UserContext;
import com.chatapp.dto.ConversationResponse;
import com.chatapp.dto.CreateGroupRequest;
import com.chatapp.dto.GroupInvitationResponse;
import com.chatapp.dto.InviteGroupMembersRequest;
import com.chatapp.dto.UpdateGroupMemberProfileRequest;
import com.chatapp.dto.UpdateGroupRequest;
import com.chatapp.service.ConversationService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import javax.validation.Valid;
import java.util.List;

@RestController
@RequestMapping("/api/conversations")
public class ConversationController {

    private final ConversationService conversationService;

    public ConversationController(ConversationService conversationService) {
        this.conversationService = conversationService;
    }

    @GetMapping
    public Result<List<ConversationResponse>> listConversations() {
        return Result.success(conversationService.listConversations(currentUserId()));
    }

    @PostMapping("/groups")
    public Result<ConversationResponse> createGroup(@Valid @RequestBody CreateGroupRequest request) {
        return Result.success(conversationService.createGroup(currentUserId(), request));
    }

    @PutMapping("/groups/{conversationId}")
    public Result<ConversationResponse> updateGroup(
            @PathVariable Long conversationId,
            @Valid @RequestBody UpdateGroupRequest request) {
        return Result.success(conversationService.updateGroup(currentUserId(), conversationId, request));
    }

    @PutMapping("/groups/{conversationId}/member-profile")
    public Result<ConversationResponse> updateGroupMemberProfile(
            @PathVariable Long conversationId,
            @Valid @RequestBody UpdateGroupMemberProfileRequest request) {
        return Result.success(conversationService.updateGroupMemberProfile(currentUserId(), conversationId, request));
    }

    @PostMapping("/groups/{conversationId}/invitations")
    public Result<Void> inviteGroupMembers(
            @PathVariable Long conversationId,
            @RequestBody InviteGroupMembersRequest request) {
        conversationService.inviteGroupMembers(currentUserId(), conversationId, request);
        return Result.success("邀请已发送");
    }

    @GetMapping("/group-invitations")
    public Result<List<GroupInvitationResponse>> listGroupInvitations() {
        return Result.success(conversationService.listPendingGroupInvitations(currentUserId()));
    }

    @PostMapping("/group-invitations/{invitationId}/accept")
    public Result<ConversationResponse> acceptGroupInvitation(@PathVariable Long invitationId) {
        return Result.success(conversationService.acceptGroupInvitation(currentUserId(), invitationId));
    }

    @PostMapping("/group-invitations/{invitationId}/approve")
    public Result<ConversationResponse> approveGroupInvitation(@PathVariable Long invitationId) {
        return Result.success(conversationService.approveGroupInvitation(currentUserId(), invitationId));
    }

    @PostMapping("/group-invitations/{invitationId}/reject")
    public Result<Void> rejectGroupInvitation(@PathVariable Long invitationId) {
        conversationService.rejectGroupInvitation(currentUserId(), invitationId);
        return Result.success("已拒绝");
    }

    private Long currentUserId() {
        Long userId = UserContext.getUserId();
        if (userId == null) {
            throw new BusinessException("请先登录");
        }
        return userId;
    }
}
