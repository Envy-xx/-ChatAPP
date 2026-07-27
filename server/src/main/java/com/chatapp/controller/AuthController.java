package com.chatapp.controller;

import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.chatapp.common.BusinessException;
import com.chatapp.common.Result;
import com.chatapp.common.TokenBlacklist;
import com.chatapp.common.UserContext;
import com.chatapp.dto.LoginRequest;
import com.chatapp.dto.LoginResponse;
import com.chatapp.dto.PhoneLoginRequest;
import com.chatapp.dto.RegisterRequest;
import com.chatapp.dto.ResetPasswordRequest;
import com.chatapp.dto.SmsCodeRequest;
import com.chatapp.entity.User;
import com.chatapp.mapper.UserMapper;
import com.chatapp.service.AuthService;
import com.chatapp.service.LoginSessionService;
import com.chatapp.service.SmsService;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import javax.servlet.http.HttpServletRequest;
import javax.validation.Valid;

@Validated
@RestController
@RequestMapping("/api/auth")
public class AuthController {

    private final AuthService authService;
    private final UserMapper userMapper;
    private final TokenBlacklist tokenBlacklist;
    private final SmsService smsService;
    private final LoginSessionService loginSessionService;

    public AuthController(
            AuthService authService,
            UserMapper userMapper,
            TokenBlacklist tokenBlacklist,
            SmsService smsService,
            LoginSessionService loginSessionService) {
        this.authService = authService;
        this.userMapper = userMapper;
        this.tokenBlacklist = tokenBlacklist;
        this.smsService = smsService;
        this.loginSessionService = loginSessionService;
    }

    @PostMapping("/register")
    public Result<Void> register(@Valid @RequestBody RegisterRequest request) {
        authService.register(request);
        return Result.success("注册成功");
    }

    @PostMapping("/login")
    public Result<LoginResponse> login(@Valid @RequestBody LoginRequest request) {
        return Result.success("登录成功", authService.login(request));
    }

    @PostMapping("/sms/code")
    public Result<Void> sendSmsCode(@Valid @RequestBody SmsCodeRequest request) {
        String scene = request.getScene();
        if (!"register".equals(scene) && !"login".equals(scene) && !"reset".equals(scene)) {
            throw new BusinessException("验证码场景不正确");
        }
        boolean phoneExists = userMapper.selectCount(new com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper<User>()
                .eq(User::getPhone, request.getPhone())) > 0;
        if ("register".equals(scene) && phoneExists) {
            throw new BusinessException("手机号已绑定账号");
        }
        if (!"register".equals(scene) && !phoneExists) {
            throw new BusinessException("手机号未绑定账号");
        }
        smsService.sendCode(request.getPhone(), scene);
        return Result.success("验证码已发送");
    }

    @PostMapping("/phone-login")
    public Result<LoginResponse> phoneLogin(@Valid @RequestBody PhoneLoginRequest request) {
        return Result.success("登录成功", authService.phoneLogin(request));
    }

    @PostMapping("/reset-password")
    public Result<Void> resetPassword(@Valid @RequestBody ResetPasswordRequest request) {
        authService.resetPassword(request);
        return Result.success("密码已重置");
    }

    @PostMapping("/logout")
    public Result<Void> logout(HttpServletRequest request) {
        Long userId = UserContext.getUserId();
        if (userId == null) {
            throw new BusinessException("请先登录");
        }
        String authorization = request.getHeader("Authorization");
        if (authorization != null && authorization.startsWith("Bearer ")) {
            String token = authorization.substring("Bearer ".length());
            tokenBlacklist.add(token);
            loginSessionService.removeToken(token);
        }
        userMapper.update(null, new LambdaUpdateWrapper<User>()
                .eq(User::getId, userId)
                .set(User::getOnlineStatus, "offline")
                .set(User::getLastActiveAt, null));
        return Result.success("退出成功");
    }
}
