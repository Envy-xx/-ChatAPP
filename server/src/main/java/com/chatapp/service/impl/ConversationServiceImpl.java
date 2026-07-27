package com.chatapp.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.chatapp.common.BusinessException;
import com.chatapp.dto.ConversationResponse;
import com.chatapp.dto.CreateGroupRequest;
import com.chatapp.dto.GroupInvitationResponse;
import com.chatapp.dto.InviteGroupMembersRequest;
import com.chatapp.dto.UpdateGroupMemberProfileRequest;
import com.chatapp.dto.UpdateGroupRequest;
import com.chatapp.entity.Conversation;
import com.chatapp.entity.ConversationMember;
import com.chatapp.entity.GroupInvitation;
import com.chatapp.entity.Message;
import com.chatapp.entity.User;
import com.chatapp.mapper.ConversationMapper;
import com.chatapp.mapper.ConversationMemberMapper;
import com.chatapp.mapper.GroupInvitationMapper;
import com.chatapp.mapper.MessageMapper;
import com.chatapp.mapper.UserMapper;
import com.chatapp.service.ConversationService;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.Collections;
import java.util.Comparator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Objects;
import java.util.Set;
import java.util.stream.Collectors;

@Service
public class ConversationServiceImpl implements ConversationService {

    private final ConversationMapper conversationMapper;
    private final ConversationMemberMapper conversationMemberMapper;
    private final GroupInvitationMapper groupInvitationMapper;
    private final MessageMapper messageMapper;
    private final UserMapper userMapper;

    public ConversationServiceImpl(
            ConversationMapper conversationMapper,
            ConversationMemberMapper conversationMemberMapper,
            GroupInvitationMapper groupInvitationMapper,
            MessageMapper messageMapper,
            UserMapper userMapper) {
        this.conversationMapper = conversationMapper;
        this.conversationMemberMapper = conversationMemberMapper;
        this.groupInvitationMapper = groupInvitationMapper;
        this.messageMapper = messageMapper;
        this.userMapper = userMapper;
    }

    @Override
    public List<ConversationResponse> listConversations(Long userId) {
        List<ConversationMember> members = conversationMemberMapper.selectList(new LambdaQueryWrapper<ConversationMember>()
                .eq(ConversationMember::getUserId, userId)
                .isNull(ConversationMember::getLeftAt));
        if (members.isEmpty()) {
            return Collections.emptyList();
        }

        return members.stream()
                .map(member -> buildConversation(userId, member))
                .filter(Objects::nonNull)
                .sorted(Comparator.comparing(ConversationResponse::getLastMessageAt, Comparator.nullsLast(Comparator.reverseOrder())))
                .collect(Collectors.toList());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public ConversationResponse createGroup(Long userId, CreateGroupRequest request) {
        LocalDateTime now = LocalDateTime.now();
        Conversation conversation = new Conversation();
        conversation.setType("group");
        conversation.setTitle(request.getTitle().trim());
        conversation.setAvatarUrl(trimToNull(request.getAvatarUrl()));
        conversation.setOwnerId(userId);
        conversation.setCreatedAt(now);
        conversation.setUpdatedAt(now);
        conversationMapper.insert(conversation);

        addConversationMember(conversation.getId(), userId, "owner", now);

        Set<Long> inviteeIds = new LinkedHashSet<>();
        if (request.getMemberIds() != null) {
            inviteeIds.addAll(request.getMemberIds());
        }
        inviteeIds.remove(userId);
        for (Long inviteeId : inviteeIds) {
            if (inviteeId != null && userMapper.selectById(inviteeId) != null) {
                createInvitation(conversation.getId(), userId, inviteeId, now);
            }
        }

        ConversationMember ownerMember = conversationMemberMapper.selectOne(new LambdaQueryWrapper<ConversationMember>()
                .eq(ConversationMember::getConversationId, conversation.getId())
                .eq(ConversationMember::getUserId, userId)
                .last("LIMIT 1"));
        return buildConversation(userId, ownerMember);
    }

    @Override
    public List<GroupInvitationResponse> listPendingGroupInvitations(Long userId) {
        List<GroupInvitation> invitations = groupInvitationMapper.selectList(new LambdaQueryWrapper<GroupInvitation>()
                .eq(GroupInvitation::getInviteeId, userId)
                .eq(GroupInvitation::getStatus, "pending")
                .orderByDesc(GroupInvitation::getCreatedAt));

        List<Conversation> ownedGroups = conversationMapper.selectList(new LambdaQueryWrapper<Conversation>()
                .eq(Conversation::getType, "group")
                .eq(Conversation::getOwnerId, userId));
        Set<Long> ownedGroupIds = ownedGroups.stream().map(Conversation::getId).collect(Collectors.toSet());
        if (!ownedGroupIds.isEmpty()) {
            invitations.addAll(groupInvitationMapper.selectList(new LambdaQueryWrapper<GroupInvitation>()
                    .in(GroupInvitation::getConversationId, ownedGroupIds)
                    .eq(GroupInvitation::getStatus, "accepted")
                    .orderByDesc(GroupInvitation::getHandledAt)));
        }

        return invitations.stream()
                .filter(invitation -> !isConversationMember(invitation.getConversationId(), invitation.getInviteeId()))
                .map(invitation -> buildInvitationResponse(invitation, userId))
                .filter(Objects::nonNull)
                .collect(Collectors.toList());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public ConversationResponse acceptGroupInvitation(Long userId, Long invitationId) {
        GroupInvitation invitation = getPendingInvitation(userId, invitationId);
        LocalDateTime now = LocalDateTime.now();
        invitation.setStatus("accepted");
        invitation.setHandledAt(now);
        groupInvitationMapper.updateById(invitation);

        Conversation conversation = getGroupConversation(invitation.getConversationId());
        if (userId.equals(conversation.getOwnerId()) || invitation.getInviterId().equals(conversation.getOwnerId())) {
            addConversationMember(invitation.getConversationId(), userId, "member", now);
        }

        ConversationMember member = conversationMemberMapper.selectOne(new LambdaQueryWrapper<ConversationMember>()
                .eq(ConversationMember::getConversationId, invitation.getConversationId())
                .eq(ConversationMember::getUserId, userId)
                .last("LIMIT 1"));
        return buildConversation(userId, member);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public ConversationResponse approveGroupInvitation(Long userId, Long invitationId) {
        GroupInvitation invitation = groupInvitationMapper.selectById(invitationId);
        if (invitation == null || !"accepted".equals(invitation.getStatus())) {
            throw new BusinessException("群审批不存在或已处理");
        }
        Conversation conversation = getGroupConversation(invitation.getConversationId());
        if (!userId.equals(conversation.getOwnerId())) {
            throw new BusinessException("只有群主可以审批入群");
        }
        LocalDateTime now = LocalDateTime.now();
        if (!isConversationMember(invitation.getConversationId(), invitation.getInviteeId())) {
            addConversationMember(invitation.getConversationId(), invitation.getInviteeId(), "member", now);
        }
        invitation.setStatus("approved");
        invitation.setHandledAt(now);
        groupInvitationMapper.updateById(invitation);
        return buildConversation(userId, findConversationMember(invitation.getConversationId(), userId));
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void rejectGroupInvitation(Long userId, Long invitationId) {
        GroupInvitation invitation = groupInvitationMapper.selectById(invitationId);
        if (invitation == null) {
            throw new BusinessException("群邀请不存在或已处理");
        }
        Conversation conversation = getGroupConversation(invitation.getConversationId());
        boolean inviteeRejecting = userId.equals(invitation.getInviteeId()) && "pending".equals(invitation.getStatus());
        boolean ownerRejecting = userId.equals(conversation.getOwnerId()) && "accepted".equals(invitation.getStatus());
        if (!inviteeRejecting && !ownerRejecting) {
            throw new BusinessException("不能处理该群邀请");
        }
        invitation.setStatus("rejected");
        invitation.setHandledAt(LocalDateTime.now());
        groupInvitationMapper.updateById(invitation);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public ConversationResponse updateGroup(Long userId, Long conversationId, UpdateGroupRequest request) {
        Conversation conversation = getGroupConversation(conversationId);
        ensureGroupOwner(conversation, userId);
        boolean changed = false;
        if (request.getTitle() != null && !request.getTitle().trim().isEmpty()) {
            conversation.setTitle(request.getTitle().trim());
            changed = true;
        }
        if (request.getAvatarUrl() != null) {
            conversation.setAvatarUrl(trimToNull(request.getAvatarUrl()));
            changed = true;
        }
        if (changed) {
            conversation.setUpdatedAt(LocalDateTime.now());
            conversationMapper.updateById(conversation);
        }
        ConversationMember member = findConversationMember(conversationId, userId);
        return buildConversation(userId, member);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public ConversationResponse updateGroupMemberProfile(Long userId, Long conversationId, UpdateGroupMemberProfileRequest request) {
        getGroupConversation(conversationId);
        if (request == null) {
            throw new BusinessException("缺少群设置参数");
        }
        ConversationMember member = findConversationMember(conversationId, userId);
        if (member == null) {
            throw new BusinessException("你不在该群聊中");
        }
        member.setGroupRemark(trimToNull(request.getGroupRemark()));
        member.setMemberNickname(trimToNull(request.getMemberNickname()));
        conversationMemberMapper.updateById(member);
        return buildConversation(userId, member);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void inviteGroupMembers(Long userId, Long conversationId, InviteGroupMembersRequest request) {
        getGroupConversation(conversationId);
        ensureConversationMember(conversationId, userId);
        if (request == null || request.getMemberIds() == null || request.getMemberIds().isEmpty()) {
            throw new BusinessException("请选择要邀请的好友");
        }
        LocalDateTime now = LocalDateTime.now();
        Set<Long> inviteeIds = new LinkedHashSet<>(request.getMemberIds());
        inviteeIds.remove(userId);
        for (Long inviteeId : inviteeIds) {
            if (inviteeId == null || userMapper.selectById(inviteeId) == null) {
                continue;
            }
            if (isConversationMember(conversationId, inviteeId)) {
                continue;
            }
            createInvitation(conversationId, userId, inviteeId, now);
        }
    }

    private ConversationResponse buildConversation(Long userId, ConversationMember member) {
        if (member == null) {
            return null;
        }
        Conversation conversation = conversationMapper.selectById(member.getConversationId());
        if (conversation == null) {
            return null;
        }

        ConversationResponse response = new ConversationResponse();
        response.setId(conversation.getId());
        response.setType(conversation.getType());
        response.setUnreadCount(member.getUnreadCount() == null ? 0 : member.getUnreadCount());
        response.setMuted(Boolean.TRUE.equals(member.getMuted()));
        response.setLastMessageAt(conversation.getLastMessageAt());

        Message lastMessage = conversation.getLastMessageId() == null ? null : messageMapper.selectById(conversation.getLastMessageId());
        response.setLastMessagePreview(buildPreview(lastMessage));

        if ("private".equals(conversation.getType())) {
            fillPrivateConversation(userId, conversation.getId(), response);
        } else {
            response.setGroupTitle(conversation.getTitle());
            response.setGroupRemark(member.getGroupRemark());
            response.setMemberNickname(member.getMemberNickname());
            response.setTitle(firstNonBlank(member.getGroupRemark(), conversation.getTitle(), "群聊"));
            response.setAvatarUrl(conversation.getAvatarUrl());
            response.setOwnerId(conversation.getOwnerId());
            response.setOwner(userId.equals(conversation.getOwnerId()));
            response.setMemberCount(countMembers(conversation.getId()));
        }
        return response;
    }

    private GroupInvitationResponse buildInvitationResponse(GroupInvitation invitation, Long userId) {
        Conversation conversation = conversationMapper.selectById(invitation.getConversationId());
        User inviter = userMapper.selectById(invitation.getInviterId());
        User invitee = userMapper.selectById(invitation.getInviteeId());
        if (conversation == null || inviter == null) {
            return null;
        }
        GroupInvitationResponse response = new GroupInvitationResponse();
        response.setId(invitation.getId());
        response.setConversationId(invitation.getConversationId());
        response.setGroupName(conversation.getTitle());
        response.setGroupAvatarUrl(conversation.getAvatarUrl());
        response.setInviterId(invitation.getInviterId());
        response.setInviterName(inviter.getNickname());
        response.setInviterAvatarUrl(inviter.getAvatarUrl());
        response.setInviteeId(invitation.getInviteeId());
        response.setInviteeName(invitee == null ? "未知用户" : invitee.getNickname());
        response.setStatus(invitation.getStatus());
        response.setOwnerApproval(userId.equals(conversation.getOwnerId()) && "accepted".equals(invitation.getStatus()));
        response.setCreatedAt(invitation.getCreatedAt());
        return response;
    }

    private void fillPrivateConversation(Long userId, Long conversationId, ConversationResponse response) {
        ConversationMember peerMember = conversationMemberMapper.selectList(new LambdaQueryWrapper<ConversationMember>()
                        .eq(ConversationMember::getConversationId, conversationId)
                        .ne(ConversationMember::getUserId, userId)
                        .isNull(ConversationMember::getLeftAt)
                        .last("LIMIT 1"))
                .stream()
                .findFirst()
                .orElse(null);
        if (peerMember == null) {
            response.setTitle("未知用户");
            return;
        }
        User peer = userMapper.selectById(peerMember.getUserId());
        response.setReceiverId(peerMember.getUserId());
        if (peer == null) {
            response.setTitle("未知用户");
            return;
        }
        response.setTitle(peer.getNickname());
        response.setAvatarUrl(peer.getAvatarUrl());
    }

    private Integer countMembers(Long conversationId) {
        Long count = conversationMemberMapper.selectCount(new LambdaQueryWrapper<ConversationMember>()
                .eq(ConversationMember::getConversationId, conversationId)
                .isNull(ConversationMember::getLeftAt));
        return count == null ? 0 : count.intValue();
    }

    private ConversationMember findConversationMember(Long conversationId, Long userId) {
        return conversationMemberMapper.selectOne(new LambdaQueryWrapper<ConversationMember>()
                .eq(ConversationMember::getConversationId, conversationId)
                .eq(ConversationMember::getUserId, userId)
                .isNull(ConversationMember::getLeftAt)
                .last("LIMIT 1"));
    }

    private Conversation getGroupConversation(Long conversationId) {
        Conversation conversation = conversationMapper.selectById(conversationId);
        if (conversation == null || !"group".equals(conversation.getType())) {
            throw new BusinessException("群聊不存在");
        }
        return conversation;
    }

    private void ensureConversationMember(Long conversationId, Long userId) {
        if (!isConversationMember(conversationId, userId)) {
            throw new BusinessException("你不在该群聊中");
        }
    }

    private void ensureGroupOwner(Conversation conversation, Long userId) {
        if (!userId.equals(conversation.getOwnerId())) {
            throw new BusinessException("只有群主可以管理群资料");
        }
    }

    private boolean isConversationMember(Long conversationId, Long userId) {
        Long count = conversationMemberMapper.selectCount(new LambdaQueryWrapper<ConversationMember>()
                .eq(ConversationMember::getConversationId, conversationId)
                .eq(ConversationMember::getUserId, userId)
                .isNull(ConversationMember::getLeftAt));
        return count != null && count > 0;
    }

    private void addConversationMember(Long conversationId, Long userId, String role, LocalDateTime joinedAt) {
        ConversationMember member = new ConversationMember();
        member.setConversationId(conversationId);
        member.setUserId(userId);
        member.setRole(role);
        member.setMuted(false);
        member.setUnreadCount(0);
        member.setJoinedAt(joinedAt);
        conversationMemberMapper.insert(member);
    }

    private void createInvitation(Long conversationId, Long inviterId, Long inviteeId, LocalDateTime now) {
        Long exists = groupInvitationMapper.selectCount(new LambdaQueryWrapper<GroupInvitation>()
                .eq(GroupInvitation::getConversationId, conversationId)
                .eq(GroupInvitation::getInviteeId, inviteeId)
                .in(GroupInvitation::getStatus, "pending", "accepted"));
        if (exists != null && exists > 0) {
            return;
        }
        GroupInvitation invitation = new GroupInvitation();
        invitation.setConversationId(conversationId);
        invitation.setInviterId(inviterId);
        invitation.setInviteeId(inviteeId);
        invitation.setStatus("pending");
        invitation.setCreatedAt(now);
        groupInvitationMapper.insert(invitation);
    }

    private GroupInvitation getPendingInvitation(Long userId, Long invitationId) {
        GroupInvitation invitation = groupInvitationMapper.selectById(invitationId);
        if (invitation == null || !userId.equals(invitation.getInviteeId()) || !"pending".equals(invitation.getStatus())) {
            throw new BusinessException("群邀请不存在或已处理");
        }
        return invitation;
    }

    private String buildPreview(Message message) {
        if (message == null) {
            return "暂无消息";
        }
        if ("image".equals(message.getMessageType())) {
            return "[图片]";
        }
        if ("video".equals(message.getMessageType())) {
            return "[视频]";
        }
        if ("file".equals(message.getMessageType())) {
            return "[文件]";
        }
        return message.getContent();
    }

    private String trimToNull(String value) {
        if (value == null || value.trim().isEmpty()) {
            return null;
        }
        return value.trim();
    }

    private String firstNonBlank(String... values) {
        for (String value : values) {
            if (value != null && !value.trim().isEmpty()) {
                return value.trim();
            }
        }
        return "";
    }
}
