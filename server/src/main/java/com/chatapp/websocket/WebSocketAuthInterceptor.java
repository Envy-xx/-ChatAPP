package com.chatapp.websocket;

import com.chatapp.common.JwtUtil;
import com.chatapp.service.LoginSessionService;
import org.springframework.http.server.ServerHttpRequest;
import org.springframework.http.server.ServerHttpResponse;
import org.springframework.http.server.ServletServerHttpRequest;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.WebSocketHandler;
import org.springframework.web.socket.server.HandshakeInterceptor;

import javax.servlet.http.HttpServletRequest;
import java.util.Map;

@Component
public class WebSocketAuthInterceptor implements HandshakeInterceptor {

    public static final String USER_ID_ATTR = "userId";
    public static final String TOKEN_ATTR = "token";

    private final JwtUtil jwtUtil;
    private final LoginSessionService loginSessionService;

    public WebSocketAuthInterceptor(JwtUtil jwtUtil, LoginSessionService loginSessionService) {
        this.jwtUtil = jwtUtil;
        this.loginSessionService = loginSessionService;
    }

    @Override
    public boolean beforeHandshake(
            ServerHttpRequest request,
            ServerHttpResponse response,
            WebSocketHandler wsHandler,
            Map<String, Object> attributes) {
        if (!(request instanceof ServletServerHttpRequest)) {
            return false;
        }

        HttpServletRequest servletRequest = ((ServletServerHttpRequest) request).getServletRequest();
        String token = servletRequest.getParameter("token");
        if (token == null || token.trim().isEmpty()) {
            token = readBearerToken(servletRequest.getHeader("Authorization"));
        }
        if (token == null || token.trim().isEmpty()) {
            return false;
        }

        try {
            Long userId = jwtUtil.parseUserId(token);
            if (!loginSessionService.isTokenActive(userId, token)) {
                return false;
            }
            attributes.put(USER_ID_ATTR, userId);
            attributes.put(TOKEN_ATTR, token);
            return true;
        } catch (Exception exception) {
            return false;
        }
    }

    @Override
    public void afterHandshake(
            ServerHttpRequest request,
            ServerHttpResponse response,
            WebSocketHandler wsHandler,
            Exception exception) {
    }

    private String readBearerToken(String authorization) {
        if (authorization == null || !authorization.startsWith("Bearer ")) {
            return null;
        }
        return authorization.substring("Bearer ".length());
    }
}
