package com.chatapp.service.impl;

import com.chatapp.service.LoginSessionService;
import org.springframework.stereotype.Service;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class LoginSessionServiceImpl implements LoginSessionService {

    private final Map<Long, String> userTokens = new ConcurrentHashMap<>();
    private final Map<String, Long> tokenUsers = new ConcurrentHashMap<>();

    @Override
    public String registerLogin(Long userId, String token) {
        String oldToken = userTokens.put(userId, token);
        if (oldToken != null && !oldToken.equals(token)) {
            tokenUsers.remove(oldToken);
        }
        tokenUsers.put(token, userId);
        return oldToken;
    }

    @Override
    public boolean isTokenActive(Long userId, String token) {
        if (userId == null || token == null || token.trim().isEmpty()) {
            return false;
        }
        String activeToken = userTokens.get(userId);
        if (activeToken == null) {
            String oldToken = userTokens.putIfAbsent(userId, token);
            if (oldToken == null) {
                tokenUsers.put(token, userId);
                return true;
            }
            activeToken = oldToken;
        }
        return token.equals(activeToken);
    }

    @Override
    public void removeToken(String token) {
        Long userId = tokenUsers.remove(token);
        if (userId != null) {
            userTokens.remove(userId, token);
        }
    }
}
