package com.chatapp.dto;

import lombok.Data;

import java.util.List;

@Data
public class MessageHistoryResponse {

    private Long conversationId;

    private Integer unreadCount;

    private List<ChatMessageResponse> list;

    public MessageHistoryResponse(Long conversationId, Integer unreadCount, List<ChatMessageResponse> list) {
        this.conversationId = conversationId;
        this.unreadCount = unreadCount;
        this.list = list;
    }
}
