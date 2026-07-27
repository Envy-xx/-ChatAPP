package com.chatapp.websocket;

import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.chatapp.dto.ChatMessageResponse;
import com.chatapp.dto.SendMessageRequest;
import com.chatapp.dto.WebSocketEnvelope;
import com.chatapp.entity.ConversationMember;
import com.chatapp.entity.User;
import com.chatapp.mapper.ConversationMemberMapper;
import com.chatapp.mapper.UserMapper;
import com.chatapp.service.MessageService;
import com.chatapp.service.WebSocketSessionService;
import com.chatapp.service.impl.WebSocketSessionServiceImpl;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.CloseStatus;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;
import org.springframework.web.socket.handler.TextWebSocketHandler;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

@Component
public class ChatWebSocketHandler extends TextWebSocketHandler {

    private final ObjectMapper objectMapper;
    private final UserMapper userMapper;
    private final ConversationMemberMapper conversationMemberMapper;
    private final MessageService messageService;
    private final WebSocketSessionService webSocketSessionService;

    public ChatWebSocketHandler(
            ObjectMapper objectMapper,
            UserMapper userMapper,
            ConversationMemberMapper conversationMemberMapper,
            MessageService messageService,
            WebSocketSessionService webSocketSessionService) {
        this.objectMapper = objectMapper;
        this.userMapper = userMapper;
        this.conversationMemberMapper = conversationMemberMapper;
        this.messageService = messageService;
        this.webSocketSessionService = webSocketSessionService;
    }

    @Override
    public void afterConnectionEstablished(WebSocketSession session) {
        Long userId = getUserId(session);
        webSocketSessionService.addSession(userId, session);
        updateOnlineStatus(userId, "online");
        webSocketSessionService.sendToUser(userId, new WebSocketEnvelope<>("user:online", Map.of("userId", userId)));
        pushOfflineMessages(userId);
    }

    @Override
    protected void handleTextMessage(WebSocketSession session, TextMessage message) {
        Long senderId = getUserId(session);
        try {
            WebSocketEnvelope<Map<String, Object>> envelope = objectMapper.readValue(
                    message.getPayload(),
                    new TypeReference<WebSocketEnvelope<Map<String, Object>>>() {
                    });
            if ("message:send".equals(envelope.getType())) {
                handleSendMessage(senderId, envelope.getData());
                return;
            }
            sendError(session, "不支持的消息类型");
        } catch (Exception exception) {
            sendError(session, exception.getMessage() == null ? "消息发送失败" : exception.getMessage());
        }
    }

    @Override
    public void afterConnectionClosed(WebSocketSession session, CloseStatus status) {
        Long userId = getUserId(session);
        webSocketSessionService.removeSession(userId, session);
        if (Boolean.TRUE.equals(session.getAttributes().get(WebSocketSessionServiceImpl.KICKED_ATTR))) {
            return;
        }
        if (!webSocketSessionService.isOnline(userId)) {
            updateOnlineStatus(userId, "offline");
        }
    }

    private void handleSendMessage(Long senderId, Map<String, Object> data) {
        SendMessageRequest request = objectMapper.convertValue(data, SendMessageRequest.class);
        boolean receiverOnline = request.getReceiverId() != null && webSocketSessionService.isOnline(request.getReceiverId());
        ChatMessageResponse savedMessage = messageService.sendMessage(senderId, request, receiverOnline);

        WebSocketEnvelope<ChatMessageResponse> sentEnvelope = new WebSocketEnvelope<>("message:sent", savedMessage);
        webSocketSessionService.sendToUser(senderId, sentEnvelope);

        WebSocketEnvelope<ChatMessageResponse> receiveEnvelope = new WebSocketEnvelope<>("message:receive", savedMessage);
        if (savedMessage.getReceiverId() != null) {
            if (receiverOnline) {
                webSocketSessionService.sendToUser(savedMessage.getReceiverId(), receiveEnvelope);
            }
            return;
        }

        List<ConversationMember> members = conversationMemberMapper.selectList(new LambdaQueryWrapper<ConversationMember>()
                .eq(ConversationMember::getConversationId, savedMessage.getConversationId())
                .isNull(ConversationMember::getLeftAt));
        for (ConversationMember member : members) {
            if (!senderId.equals(member.getUserId())) {
                webSocketSessionService.sendToUser(member.getUserId(), receiveEnvelope);
            }
        }
    }

    private void pushOfflineMessages(Long userId) {
        List<ChatMessageResponse> messages = messageService.pullOfflineMessages(userId);
        if (!messages.isEmpty()) {
            webSocketSessionService.sendToUser(userId, new WebSocketEnvelope<>("message:offline", Map.of("list", messages)));
        }
    }

    private void updateOnlineStatus(Long userId, String status) {
        userMapper.update(null, new LambdaUpdateWrapper<User>()
                .eq(User::getId, userId)
                .set(User::getOnlineStatus, status)
                .set(User::getLastActiveAt, LocalDateTime.now()));
    }

    private Long getUserId(WebSocketSession session) {
        Object value = session.getAttributes().get(WebSocketAuthInterceptor.USER_ID_ATTR);
        if (value instanceof Long) {
            return (Long) value;
        }
        return Long.valueOf(String.valueOf(value));
    }

    private void sendError(WebSocketSession session, String message) {
        try {
            session.sendMessage(new TextMessage(objectMapper.writeValueAsString(
                    new WebSocketEnvelope<>("error", Map.of("message", message)))));
        } catch (Exception ignored) {
        }
    }
}
