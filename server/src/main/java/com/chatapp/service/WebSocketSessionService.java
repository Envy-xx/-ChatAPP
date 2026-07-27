package com.chatapp.service;

import org.springframework.web.socket.WebSocketSession;

public interface WebSocketSessionService {

    void addSession(Long userId, WebSocketSession session);

    void removeSession(Long userId, WebSocketSession session);

    WebSocketSession getSession(Long userId);

    boolean isOnline(Long userId);

    void sendToUser(Long userId, Object message);

    void kickUser(Long userId, String reason);
}
