package com.chatapp.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.chatapp.common.BusinessException;
import com.chatapp.common.JwtUtil;
import com.chatapp.dto.LoginRequest;
import com.chatapp.dto.LoginResponse;
import com.chatapp.dto.PhoneLoginRequest;
import com.chatapp.dto.RegisterRequest;
import com.chatapp.dto.ResetPasswordRequest;
import com.chatapp.dto.UserResponse;
import com.chatapp.entity.User;
import com.chatapp.mapper.UserMapper;
import com.chatapp.service.AuthService;
import com.chatapp.service.LoginSessionService;
import com.chatapp.service.SmsService;
import com.chatapp.service.WebSocketSessionService;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;

@Service
public class AuthServiceImpl implements AuthService {

    private final UserMapper userMapper;
    private final PasswordEncoder passwordEncoder;
    private final JwtUtil jwtUtil;
    private final SmsService smsService;
    private final LoginSessionService loginSessionService;
    private final WebSocketSessionService webSocketSessionService;

    public AuthServiceImpl(
            UserMapper userMapper,
            PasswordEncoder passwordEncoder,
            JwtUtil jwtUtil,
            SmsService smsService,
            LoginSessionService loginSessionService,
            WebSocketSessionService webSocketSessionService) {
        this.userMapper = userMapper;
        this.passwordEncoder = passwordEncoder;
        this.jwtUtil = jwtUtil;
        this.smsService = smsService;
        this.loginSessionService = loginSessionService;
        this.webSocketSessionService = webSocketSessionService;
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void register(RegisterRequest request) {
        Long accountCount = userMapper.selectCount(new LambdaQueryWrapper<User>()
                .eq(User::getAccount, request.getAccount()));
        if (accountCount > 0) {
            throw new BusinessException("账号已存在");
        }

        String phone = request.getPhone().trim();
        Long phoneCount = userMapper.selectCount(new LambdaQueryWrapper<User>()
                .eq(User::getPhone, phone));
        if (phoneCount > 0) {
            throw new BusinessException("手机号已绑定账号");
        }
        smsService.verifyAndConsume(phone, "register", request.getSmsCode());

        User user = new User();
        user.setAccount(request.getAccount());
        user.setPhone(phone);
        user.setPasswordHash(passwordEncoder.encode(request.getPassword()));
        user.setNickname(request.getNickname());
        user.setAvatarUrl(emptyToNull(request.getAvatarUrl()));
        user.setOnlineStatus("offline");
        userMapper.insert(user);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public LoginResponse login(LoginRequest request) {
        User user = userMapper.selectOne(new LambdaQueryWrapper<User>()
                .eq(User::getAccount, request.getAccount())
                .or()
                .eq(User::getPhone, request.getAccount())
                .last("LIMIT 1"));
        if (user == null || !passwordMatches(request.getPassword(), user)) {
            throw new BusinessException("账号或密码错误");
        }
        if (user.getDeletedAt() != null) {
            throw new BusinessException("账号已被禁用");
        }

        return loginUser(user);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public LoginResponse phoneLogin(PhoneLoginRequest request) {
        User user = userMapper.selectOne(new LambdaQueryWrapper<User>()
                .eq(User::getPhone, request.getPhone())
                .last("LIMIT 1"));
        if (user == null || user.getDeletedAt() != null) {
            throw new BusinessException("手机号未绑定账号");
        }
        smsService.verifyAndConsume(request.getPhone(), "login", request.getCode());
        return loginUser(user);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void resetPassword(ResetPasswordRequest request) {
        User user = userMapper.selectOne(new LambdaQueryWrapper<User>()
                .eq(User::getPhone, request.getPhone())
                .last("LIMIT 1"));
        if (user == null || user.getDeletedAt() != null) {
            throw new BusinessException("手机号未绑定账号");
        }
        smsService.verifyAndConsume(request.getPhone(), "reset", request.getCode());
        user.setPasswordHash(passwordEncoder.encode(request.getNewPassword()));
        userMapper.updateById(user);
    }

    private LoginResponse loginUser(User user) {
        user.setOnlineStatus("online");
        user.setLastActiveAt(LocalDateTime.now());
        userMapper.updateById(user);

        String token = jwtUtil.createToken(user.getId());
        String oldToken = loginSessionService.registerLogin(user.getId(), token);
        if (oldToken != null && !oldToken.equals(token)) {
            webSocketSessionService.kickUser(user.getId(), "账号已在其他设备登录，当前登录已下线");
        }
        return new LoginResponse(token, UserResponse.from(user));
    }

    private boolean passwordMatches(String rawPassword, User user) {
        String passwordHash = user.getPasswordHash();
        if (passwordHash != null && passwordHash.startsWith("$2") && passwordEncoder.matches(rawPassword, passwordHash)) {
            return true;
        }
        if ("$2a$10$demo.password.hash.replace.in.server".equals(passwordHash) && "123456".equals(rawPassword)) {
            user.setPasswordHash(passwordEncoder.encode(rawPassword));
            return true;
        }
        return false;
    }

    private String emptyToNull(String value) {
        if (value == null || value.trim().isEmpty()) {
            return null;
        }
        return value.trim();
    }
}
