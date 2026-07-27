package com.chatapp.controller;

import com.chatapp.common.BusinessException;
import com.chatapp.common.Result;
import com.chatapp.common.UserContext;
import com.chatapp.dto.BindPhoneRequest;
import com.chatapp.dto.CurrentPhoneCodeRequest;
import com.chatapp.dto.PhoneRequest;
import com.chatapp.dto.UpdateProfileRequest;
import com.chatapp.dto.UserResponse;
import com.chatapp.entity.User;
import com.chatapp.mapper.UserMapper;
import com.chatapp.service.SmsService;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import javax.validation.Valid;

@Validated
@RestController
@RequestMapping("/api/users")
public class UserController {

    private final UserMapper userMapper;
    private final SmsService smsService;

    public UserController(UserMapper userMapper, SmsService smsService) {
        this.userMapper = userMapper;
        this.smsService = smsService;
    }

    @GetMapping("/me")
    public Result<UserResponse> currentUser() {
        User user = getCurrentUser();
        return Result.success(UserResponse.from(user));
    }

    @PutMapping("/me")
    public Result<UserResponse> updateCurrentUser(@Valid @RequestBody UpdateProfileRequest request) {
        User user = getCurrentUser();
        if (request.getNickname() != null && !request.getNickname().trim().isEmpty()) {
            user.setNickname(request.getNickname().trim());
        }
        user.setAvatarUrl(emptyToNull(request.getAvatarUrl()));
        user.setSignature(emptyToNull(request.getSignature()));
        user.setGender(emptyToNull(request.getGender()));
        user.setAge(request.getAge());
        user.setLocation(emptyToNull(request.getLocation()));
        userMapper.updateById(user);
        return Result.success("保存成功", UserResponse.from(user));
    }

    @PostMapping("/me/phone/code")
    public Result<Void> sendBindPhoneCode(@Valid @RequestBody PhoneRequest request) {
        User user = getCurrentUser();
        String currentPhone = emptyToNull(user.getPhone());
        if (currentPhone != null && !currentPhone.equals(request.getPhone())) {
            throw new BusinessException("请先验证当前绑定手机号");
        }
        User existing = findByPhone(request.getPhone());
        if (existing != null && !existing.getId().equals(user.getId())) {
            throw new BusinessException("该手机号已绑定其他账号");
        }
        String templateScene = currentPhone == null ? "bindNewPhone" : "verifyBindPhone";
        smsService.sendCode(request.getPhone(), "bind", templateScene);
        return Result.success("验证码已发送");
    }

    @PostMapping("/me/phone/current/verify")
    public Result<Void> verifyCurrentPhone(@Valid @RequestBody CurrentPhoneCodeRequest request) {
        User user = getCurrentUser();
        String currentPhone = emptyToNull(user.getPhone());
        if (currentPhone == null) {
            throw new BusinessException("当前账号未绑定手机号");
        }
        smsService.verifyAndConsume(currentPhone, "bind", request.getCode());
        return Result.success("当前手机号验证通过");
    }

    @PostMapping("/me/phone/new-code")
    public Result<Void> sendNewPhoneCode(@Valid @RequestBody PhoneRequest request) {
        User user = getCurrentUser();
        String currentPhone = emptyToNull(user.getPhone());
        if (currentPhone == null) {
            throw new BusinessException("当前账号未绑定手机号，请直接绑定手机号");
        }
        if (!smsService.wasVerifiedRecently(currentPhone, "bind", 10)) {
            throw new BusinessException("请先验证当前绑定手机号");
        }
        if (currentPhone.equals(request.getPhone())) {
            throw new BusinessException("新手机号不能与当前手机号相同");
        }
        User existing = findByPhone(request.getPhone());
        if (existing != null && !existing.getId().equals(user.getId())) {
            throw new BusinessException("该手机号已绑定其他账号");
        }
        smsService.sendCode(request.getPhone(), "bind", "changePhone");
        return Result.success("验证码已发送");
    }

    @PutMapping("/me/phone")
    public Result<UserResponse> bindPhone(@Valid @RequestBody BindPhoneRequest request) {
        User user = getCurrentUser();
        String currentPhone = emptyToNull(user.getPhone());
        if (currentPhone != null) {
            if (currentPhone.equals(request.getPhone())) {
                throw new BusinessException("新手机号不能与当前手机号相同");
            }
            if (!smsService.wasVerifiedRecently(currentPhone, "bind", 10)) {
                throw new BusinessException("请先验证当前绑定手机号");
            }
        }
        User existing = findByPhone(request.getPhone());
        if (existing != null && !existing.getId().equals(user.getId())) {
            throw new BusinessException("该手机号已绑定其他账号");
        }
        smsService.verifyAndConsume(request.getPhone(), "bind", request.getCode());
        user.setPhone(request.getPhone());
        userMapper.updateById(user);
        return Result.success("绑定成功", UserResponse.from(user));
    }

    private User getCurrentUser() {
        Long userId = UserContext.getUserId();
        if (userId == null) {
            throw new BusinessException("请先登录");
        }
        User user = userMapper.selectById(userId);
        if (user == null || user.getDeletedAt() != null) {
            throw new BusinessException("用户不存在");
        }
        return user;
    }

    private String emptyToNull(String value) {
        if (value == null || value.trim().isEmpty()) {
            return null;
        }
        return value.trim();
    }

    private User findByPhone(String phone) {
        return userMapper.selectOne(new com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper<User>()
                .eq(User::getPhone, phone)
                .last("LIMIT 1"));
    }
}
