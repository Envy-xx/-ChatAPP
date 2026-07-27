package com.chatapp.service;

import com.chatapp.dto.ChatMessageResponse;
import com.chatapp.dto.MessageHistoryResponse;
import com.chatapp.dto.SendMessageRequest;

public interface MessageService {

    ChatMessageResponse sendMessage(Long senderId, SendMessageRequest request, boolean receiverOnline);

    MessageHistoryResponse listHistory(Long userId, Long conversationId, Long friendId, Integer page, Integer pageSize);

    void markRead(Long userId, Long conversationId);

    java.util.List<ChatMessageResponse> pullOfflineMessages(Long userId);
}
