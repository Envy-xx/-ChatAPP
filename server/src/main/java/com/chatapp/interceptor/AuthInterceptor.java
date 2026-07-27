package com.chatapp.interceptor;

import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.chatapp.common.JwtUtil;
import com.chatapp.common.TokenBlacklist;
import com.chatapp.common.UserContext;
import com.chatapp.entity.User;
import com.chatapp.mapper.UserMapper;
import com.chatapp.service.LoginSessionService;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.time.LocalDateTime;

@Component
public class AuthInterceptor implements HandlerInterceptor {

    private final JwtUtil jwtUtil;
    private final UserMapper userMapper;
    private final TokenBlacklist tokenBlacklist;
    private final LoginSessionService loginSessionService;

    public AuthInterceptor(
            JwtUtil jwtUtil,
            UserMapper userMapper,
            TokenBlacklist tokenBlacklist,
            LoginSessionService loginSessionService) {
        this.jwtUtil = jwtUtil;
        this.userMapper = userMapper;
        this.tokenBlacklist = tokenBlacklist;
        this.loginSessionService = loginSessionService;
    }

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) throws IOException {
        addCorsHeaders(request, response);
        if ("OPTIONS".equalsIgnoreCase(request.getMethod())) {
            response.setStatus(HttpServletResponse.SC_OK);
            return false;
        }

        String authorization = request.getHeader("Authorization");
        if (authorization == null || !authorization.startsWith("Bearer ")) {
            writeAuthFail(response, "请先登录");
            return false;
        }

        String token = authorization.substring("Bearer ".length());
        try {
            if (tokenBlacklist.contains(token)) {
                writeAuthFail(response, "登录已失效，请重新登录");
                return false;
            }
            Long userId = jwtUtil.parseUserId(token);
            if (!loginSessionService.isTokenActive(userId, token)) {
                writeAuthFail(response, "账号已在其他设备登录，请重新登录");
                return false;
            }
            UserContext.setUserId(userId);
            userMapper.update(null, new LambdaUpdateWrapper<User>()
                    .eq(User::getId, userId)
                    .set(User::getOnlineStatus, "online")
                    .set(User::getLastActiveAt, LocalDateTime.now()));
            return true;
        } catch (Exception exception) {
            writeAuthFail(response, "登录已失效，请重新登录");
            return false;
        }
    }

    private void addCorsHeaders(HttpServletRequest request, HttpServletResponse response) {
        String origin = request.getHeader("Origin");
        if (origin != null && !origin.trim().isEmpty()) {
            response.setHeader("Access-Control-Allow-Origin", origin);
            response.setHeader("Vary", "Origin");
        }
        response.setHeader("Access-Control-Allow-Credentials", "true");
        response.setHeader("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE,OPTIONS");
        response.setHeader("Access-Control-Allow-Headers", "Authorization,Content-Type,Accept,Origin,X-Requested-With");
        response.setHeader("Access-Control-Max-Age", "3600");
    }

    private void writeAuthFail(HttpServletResponse response, String message) throws IOException {
        response.setStatus(HttpServletResponse.SC_OK);
        response.setCharacterEncoding("UTF-8");
        response.setContentType("application/json;charset=UTF-8");
        response.getWriter().write("{\"code\":1,\"message\":\"" + message + "\",\"data\":null}");
    }

    @Override
    public void afterCompletion(HttpServletRequest request, HttpServletResponse response, Object handler, Exception ex) {
        UserContext.clear();
    }
}
