package com.chatapp.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.chatapp.common.BusinessException;
import com.chatapp.dto.ChatMessageResponse;
import com.chatapp.dto.MessageHistoryResponse;
import com.chatapp.dto.SendMessageRequest;
import com.chatapp.entity.Conversation;
import com.chatapp.entity.ConversationMember;
import com.chatapp.entity.Friendship;
import com.chatapp.entity.Message;
import com.chatapp.entity.User;
import com.chatapp.mapper.ConversationMapper;
import com.chatapp.mapper.ConversationMemberMapper;
import com.chatapp.mapper.FriendshipMapper;
import com.chatapp.mapper.MessageMapper;
import com.chatapp.mapper.UserMapper;
import com.chatapp.service.MessageService;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

@Service
public class MessageServiceImpl implements MessageService {

    private final UserMapper userMapper;
    private final FriendshipMapper friendshipMapper;
    private final ConversationMapper conversationMapper;
    private final ConversationMemberMapper conversationMemberMapper;
    private final MessageMapper messageMapper;

    public MessageServiceImpl(
            UserMapper userMapper,
            FriendshipMapper friendshipMapper,
            ConversationMapper conversationMapper,
            ConversationMemberMapper conversationMemberMapper,
            MessageMapper messageMapper) {
        this.userMapper = userMapper;
        this.friendshipMapper = friendshipMapper;
        this.conversationMapper = conversationMapper;
        this.conversationMemberMapper = conversationMemberMapper;
        this.messageMapper = messageMapper;
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public ChatMessageResponse sendMessage(Long senderId, SendMessageRequest request, boolean receiverOnline) {
        validateMessage(request);
        Conversation conversation = resolveSendConversation(senderId, request);
        boolean group = "group".equals(conversation.getType());
        Long receiverId = group ? null : request.getReceiverId();
        LocalDateTime now = LocalDateTime.now();

        Message message = new Message();
        message.setConversationId(conversation.getId());
        message.setSenderId(senderId);
        message.setReceiverId(receiverId);
        message.setMessageType(request.getMessageType());
        message.setContent(trimToNull(request.getContent()));
        message.setMediaUrl(trimToNull(request.getMediaUrl()));
        message.setMediaSize(request.getMediaSize());
        message.setStatus(receiverOnline || group ? "delivered" : "sent");
        message.setIsOffline(!group && !receiverOnline);
        message.setSentAt(now);
        if (receiverOnline || group) {
            message.setDeliveredAt(now);
        }
        messageMapper.insert(message);

        conversation.setLastMessageId(message.getId());
        conversation.setLastMessageAt(now);
        conversationMapper.updateById(conversation);

        increaseUnread(conversation.getId(), senderId, receiverId);
        return enrichMessage(ChatMessageResponse.from(message));
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public List<ChatMessageResponse> pullOfflineMessages(Long userId) {
        List<Message> messages = messageMapper.selectList(new LambdaQueryWrapper<Message>()
                .eq(Message::getReceiverId, userId)
                .eq(Message::getIsOffline, true)
                .isNull(Message::getDeliveredAt)
                .orderByAsc(Message::getSentAt));
        if (messages.isEmpty()) {
            return Collections.emptyList();
        }

        LocalDateTime now = LocalDateTime.now();
        for (Message message : messages) {
            message.setStatus("delivered");
            message.setDeliveredAt(now);
            messageMapper.updateById(message);
        }
        return messages.stream()
                .map(ChatMessageResponse::from)
                .map(this::enrichMessage)
                .collect(Collectors.toList());
    }

    @Override
    public MessageHistoryResponse listHistory(Long userId, Long conversationId, Long friendId, Integer page, Integer pageSize) {
        Conversation conversation = resolveConversation(userId, conversationId, friendId);
        if (conversation == null) {
            return new MessageHistoryResponse(null, 0, Collections.emptyList());
        }

        ensureConversationMember(conversation.getId(), userId);
        ConversationMember member = findConversationMember(conversation.getId(), userId);
        int unreadCount = member == null || member.getUnreadCount() == null ? 0 : member.getUnreadCount();
        int safePage = page == null || page < 1 ? 1 : page;
        int safePageSize = pageSize == null || pageSize < 1 ? 50 : Math.min(pageSize, 100);
        int offset = (safePage - 1) * safePageSize;

        List<Message> messages = messageMapper.selectList(new LambdaQueryWrapper<Message>()
                .eq(Message::getConversationId, conversation.getId())
                .orderByAsc(Message::getSentAt)
                .last("LIMIT " + offset + ", " + safePageSize));
        List<ChatMessageResponse> list = messages.stream()
                .map(ChatMessageResponse::from)
                .map(this::enrichMessage)
                .collect(Collectors.toList());
        return new MessageHistoryResponse(conversation.getId(), unreadCount, list);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void markRead(Long userId, Long conversationId) {
        if (conversationId == null) {
            return;
        }
        ensureConversationMember(conversationId, userId);
        Long lastMessageId = messageMapper.selectList(new LambdaQueryWrapper<Message>()
                        .eq(Message::getConversationId, conversationId)
                        .orderByDesc(Message::getId)
                        .last("LIMIT 1"))
                .stream()
                .findFirst()
                .map(Message::getId)
                .orElse(null);
        conversationMemberMapper.update(null, new LambdaUpdateWrapper<ConversationMember>()
                .eq(ConversationMember::getConversationId, conversationId)
                .eq(ConversationMember::getUserId, userId)
                .isNull(ConversationMember::getLeftAt)
                .set(ConversationMember::getUnreadCount, 0)
                .set(lastMessageId != null, ConversationMember::getLastReadMessageId, lastMessageId));
    }

    private Conversation resolveSendConversation(Long senderId, SendMessageRequest request) {
        if (request.getConversationId() != null) {
            Conversation conversation = conversationMapper.selectById(request.getConversationId());
            if (conversation == null) {
                throw new BusinessException("会话不存在");
            }
            ensureConversationMember(conversation.getId(), senderId);
            if ("group".equals(conversation.getType())) {
                return conversation;
            }
            validatePrivateReceiver(senderId, request.getReceiverId());
            ensureConversationMember(conversation.getId(), request.getReceiverId());
            return conversation;
        }

        validatePrivateReceiver(senderId, request.getReceiverId());
        return getOrCreatePrivateConversation(senderId, request.getReceiverId(), null);
    }

    private void validatePrivateReceiver(Long senderId, Long receiverId) {
        if (receiverId == null) {
            throw new BusinessException("缺少接收方");
        }
        if (senderId.equals(receiverId)) {
            throw new BusinessException("不能给自己发送消息");
        }
        User receiver = userMapper.selectById(receiverId);
        if (receiver == null || receiver.getDeletedAt() != null) {
            throw new BusinessException("接收方不存在");
        }
        ensureFriend(senderId, receiverId);
    }

    private void ensureFriend(Long senderId, Long receiverId) {
        Long count = friendshipMapper.selectCount(new LambdaQueryWrapper<Friendship>()
                .eq(Friendship::getUserId, senderId)
                .eq(Friendship::getFriendId, receiverId)
                .eq(Friendship::getStatus, "active"));
        if (count == null || count == 0) {
            throw new BusinessException("请先添加对方为好友");
        }
    }

    private void validateMessage(SendMessageRequest request) {
        String type = request.getMessageType();
        if (!"text".equals(type) && !"image".equals(type) && !"video".equals(type) && !"file".equals(type)) {
            throw new BusinessException("不支持的消息类型");
        }
        if ("text".equals(type) && isBlank(request.getContent())) {
            throw new BusinessException("消息内容不能为空");
        }
        if (!"text".equals(type) && isBlank(request.getMediaUrl())) {
            throw new BusinessException("附件地址不能为空");
        }
    }

    private String trimToNull(String value) {
        if (value == null || value.trim().isEmpty()) {
            return null;
        }
        return value.trim();
    }

    private boolean isBlank(String value) {
        return value == null || value.trim().isEmpty();
    }

    private Conversation getOrCreatePrivateConversation(Long senderId, Long receiverId, Long conversationId) {
        if (conversationId != null) {
            Conversation conversation = conversationMapper.selectById(conversationId);
            if (conversation == null) {
                throw new BusinessException("会话不存在");
            }
            ensureConversationMember(conversationId, senderId);
            ensureConversationMember(conversationId, receiverId);
            return conversation;
        }

        Conversation existing = findPrivateConversation(senderId, receiverId);
        if (existing != null) {
            return existing;
        }

        Conversation conversation = new Conversation();
        conversation.setType("private");
        conversationMapper.insert(conversation);
        addConversationMember(conversation.getId(), senderId);
        addConversationMember(conversation.getId(), receiverId);
        return conversation;
    }

    private Conversation resolveConversation(Long userId, Long conversationId, Long friendId) {
        if (conversationId != null) {
            Conversation conversation = conversationMapper.selectById(conversationId);
            if (conversation == null) {
                throw new BusinessException("会话不存在");
            }
            return conversation;
        }
        if (friendId == null) {
            throw new BusinessException("缺少会话参数");
        }
        return findPrivateConversation(userId, friendId);
    }

    private Conversation findPrivateConversation(Long userId, Long friendId) {
        List<ConversationMember> myMembers = conversationMemberMapper.selectList(new LambdaQueryWrapper<ConversationMember>()
                .eq(ConversationMember::getUserId, userId)
                .isNull(ConversationMember::getLeftAt));
        if (myMembers.isEmpty()) {
            return null;
        }

        Set<Long> myConversationIds = myMembers.stream()
                .map(ConversationMember::getConversationId)
                .collect(Collectors.toCollection(HashSet::new));
        List<ConversationMember> friendMembers = conversationMemberMapper.selectList(new LambdaQueryWrapper<ConversationMember>()
                .eq(ConversationMember::getUserId, friendId)
                .isNull(ConversationMember::getLeftAt));

        for (ConversationMember member : friendMembers) {
            if (myConversationIds.contains(member.getConversationId())) {
                Conversation conversation = conversationMapper.selectById(member.getConversationId());
                if (conversation != null && "private".equals(conversation.getType())) {
                    return conversation;
                }
            }
        }
        return null;
    }

    private void ensureConversationMember(Long conversationId, Long userId) {
        Long count = conversationMemberMapper.selectCount(new LambdaQueryWrapper<ConversationMember>()
                .eq(ConversationMember::getConversationId, conversationId)
                .eq(ConversationMember::getUserId, userId)
                .isNull(ConversationMember::getLeftAt));
        if (count == null || count == 0) {
            throw new BusinessException("用户不在该会话中");
        }
    }

    private ConversationMember findConversationMember(Long conversationId, Long userId) {
        return conversationMemberMapper.selectOne(new LambdaQueryWrapper<ConversationMember>()
                .eq(ConversationMember::getConversationId, conversationId)
                .eq(ConversationMember::getUserId, userId)
                .isNull(ConversationMember::getLeftAt)
                .last("LIMIT 1"));
    }

    private void addConversationMember(Long conversationId, Long userId) {
        ConversationMember member = new ConversationMember();
        member.setConversationId(conversationId);
        member.setUserId(userId);
        member.setRole("member");
        member.setMuted(false);
        member.setUnreadCount(0);
        conversationMemberMapper.insert(member);
    }

    private void increaseUnread(Long conversationId, Long senderId, Long receiverId) {
        LambdaUpdateWrapper<ConversationMember> wrapper = new LambdaUpdateWrapper<ConversationMember>()
                .eq(ConversationMember::getConversationId, conversationId)
                .ne(ConversationMember::getUserId, senderId)
                .isNull(ConversationMember::getLeftAt)
                .setSql("unread_count = unread_count + 1");
        if (receiverId != null) {
            wrapper.eq(ConversationMember::getUserId, receiverId);
        }
        conversationMemberMapper.update(null, wrapper);
    }

    private ChatMessageResponse enrichMessage(ChatMessageResponse response) {
        if (response == null || response.getSenderId() == null) {
            return response;
        }
        User sender = userMapper.selectById(response.getSenderId());
        ConversationMember member = response.getConversationId() == null
                ? null
                : findConversationMember(response.getConversationId(), response.getSenderId());
        response.setSenderName(firstNonBlank(
                member == null ? null : member.getMemberNickname(),
                sender == null ? null : sender.getNickname(),
                sender == null ? null : sender.getAccount(),
                "用户" + response.getSenderId()));
        response.setSenderAvatarUrl(sender == null ? null : sender.getAvatarUrl());
        return response;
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
