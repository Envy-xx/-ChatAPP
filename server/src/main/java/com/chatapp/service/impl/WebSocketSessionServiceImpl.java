package com.chatapp.service.impl;

import com.chatapp.service.WebSocketSessionService;
import com.chatapp.websocket.WebSocketAuthInterceptor;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.stereotype.Service;
import org.springframework.web.socket.CloseStatus;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;

import java.io.IOException;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class WebSocketSessionServiceImpl implements WebSocketSessionService {

    public static final String KICKED_ATTR = "kickedByNewLogin";

    private final Map<Long, WebSocketSession> sessionMap = new ConcurrentHashMap<>();
    private final ObjectMapper objectMapper;

    public WebSocketSessionServiceImpl(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    @Override
    public void addSession(Long userId, WebSocketSession session) {
        WebSocketSession oldSession = sessionMap.put(userId, session);
        if (oldSession != null && !oldSession.getId().equals(session.getId())) {
            if (sameToken(oldSession, session)) {
                closeSilently(oldSession);
            } else {
                closeAsKicked(oldSession, "账号已在其他设备登录，当前登录已下线");
            }
        }
    }

    @Override
    public void removeSession(Long userId, WebSocketSession session) {
        WebSocketSession current = sessionMap.get(userId);
        if (current != null && current.getId().equals(session.getId())) {
            sessionMap.remove(userId);
        }
    }

    @Override
    public WebSocketSession getSession(Long userId) {
        WebSocketSession session = sessionMap.get(userId);
        if (session == null || !session.isOpen()) {
            sessionMap.remove(userId);
            return null;
        }
        return session;
    }

    @Override
    public boolean isOnline(Long userId) {
        return getSession(userId) != null;
    }

    @Override
    public void sendToUser(Long userId, Object message) {
        WebSocketSession session = getSession(userId);
        if (session == null) {
            return;
        }
        try {
            session.sendMessage(new TextMessage(objectMapper.writeValueAsString(message)));
        } catch (IOException exception) {
            try {
                session.close();
            } catch (IOException ignored) {
            }
            sessionMap.remove(userId);
        }
    }

    @Override
    public void kickUser(Long userId, String reason) {
        WebSocketSession session = sessionMap.remove(userId);
        if (session != null) {
            closeAsKicked(session, reason);
        }
    }

    private void closeAsKicked(WebSocketSession session, String reason) {
        if (!session.isOpen()) {
            return;
        }
        session.getAttributes().put(KICKED_ATTR, true);
        try {
            Map<String, Object> data = new HashMap<>();
            data.put("message", reason);
            Object token = session.getAttributes().get(WebSocketAuthInterceptor.TOKEN_ATTR);
            if (token != null) {
                data.put("token", token);
            }
            session.sendMessage(new TextMessage(objectMapper.writeValueAsString(
                    Map.of("type", "auth:kicked", "data", data))));
        } catch (IOException ignored) {
        }
        try {
            session.close(new CloseStatus(4001, reason));
        } catch (IOException ignored) {
        }
    }

    private boolean sameToken(WebSocketSession first, WebSocketSession second) {
        Object firstToken = first.getAttributes().get(WebSocketAuthInterceptor.TOKEN_ATTR);
        Object secondToken = second.getAttributes().get(WebSocketAuthInterceptor.TOKEN_ATTR);
        return firstToken != null && firstToken.equals(secondToken);
    }

    private void closeSilently(WebSocketSession session) {
        if (!session.isOpen()) {
            return;
        }
        try {
            session.close(CloseStatus.NORMAL);
        } catch (IOException ignored) {
        }
    }
}
