package com.chatapp.dto;

import com.chatapp.entity.User;
import lombok.Data;

import java.time.LocalDateTime;

@Data
public class UserResponse {

    private Long id;

    private String account;

    private String phone;

    private String nickname;

    private String avatarUrl;

    private String signature;

    private String gender;

    private Integer age;

    private String location;

    private String onlineStatus;

    public static UserResponse from(User user) {
        UserResponse response = new UserResponse();
        response.setId(user.getId());
        response.setAccount(user.getAccount());
        response.setPhone(user.getPhone());
        response.setNickname(user.getNickname());
        response.setAvatarUrl(user.getAvatarUrl());
        response.setSignature(user.getSignature());
        response.setGender(user.getGender());
        response.setAge(user.getAge());
        response.setLocation(user.getLocation());
        response.setOnlineStatus(resolveOnlineStatus(user));
        return response;
    }

    private static String resolveOnlineStatus(User user) {
        LocalDateTime lastActiveAt = user.getLastActiveAt();
        if (lastActiveAt != null && lastActiveAt.isAfter(LocalDateTime.now().minusMinutes(2))) {
            return "online";
        }
        return "online".equals(user.getOnlineStatus()) ? "offline" : user.getOnlineStatus();
    }
}
