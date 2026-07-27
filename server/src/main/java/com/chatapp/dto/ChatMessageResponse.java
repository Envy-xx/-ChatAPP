package com.chatapp.dto;

import com.chatapp.entity.Message;
import lombok.Data;

import java.time.LocalDateTime;

@Data
public class ChatMessageResponse {

    private Long id;

    private Long conversationId;

    private Long senderId;

    private Long receiverId;

    private String senderName;

    private String senderAvatarUrl;

    private String messageType;

    private String content;

    private String mediaUrl;

    private Integer mediaSize;

    private String status;

    private Boolean isOffline;

    private LocalDateTime sentAt;

    private LocalDateTime deliveredAt;

    public static ChatMessageResponse from(Message message) {
        ChatMessageResponse response = new ChatMessageResponse();
        response.setId(message.getId());
        response.setConversationId(message.getConversationId());
        response.setSenderId(message.getSenderId());
        response.setReceiverId(message.getReceiverId());
        response.setMessageType(message.getMessageType());
        response.setContent(message.getContent());
        response.setMediaUrl(message.getMediaUrl());
        response.setMediaSize(message.getMediaSize());
        response.setStatus(message.getStatus());
        response.setIsOffline(message.getIsOffline());
        response.setSentAt(message.getSentAt());
        response.setDeliveredAt(message.getDeliveredAt());
        return response;
    }
}
