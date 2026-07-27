package com.chatapp.common;

import org.springframework.stereotype.Component;

import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class TokenBlacklist {

    private final Set<String> tokens = ConcurrentHashMap.newKeySet();

    public void add(String token) {
        if (token != null && !token.trim().isEmpty()) {
            tokens.add(token);
        }
    }

    public boolean contains(String token) {
        return token != null && tokens.contains(token);
    }
}
