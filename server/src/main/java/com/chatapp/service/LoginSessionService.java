package com.chatapp.service;

public interface LoginSessionService {

    String registerLogin(Long userId, String token);

    boolean isTokenActive(Long userId, String token);

    void removeToken(String token);
}
