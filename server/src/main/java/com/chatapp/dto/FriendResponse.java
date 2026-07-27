package com.chatapp.dto;

import com.chatapp.entity.User;
import lombok.Data;

import java.time.LocalDateTime;

@Data
public class FriendResponse {

    private Long id;

    private String account;

    private String phone;

    private String nickname;

    private String avatarUrl;

    private String signature;

    private String onlineStatus;

    private String remark;

    public static FriendResponse from(User user, String remark) {
        FriendResponse response = new FriendResponse();
        response.setId(user.getId());
        response.setAccount(user.getAccount());
        response.setPhone(user.getPhone());
        response.setNickname(user.getNickname());
        response.setAvatarUrl(user.getAvatarUrl());
        response.setSignature(user.getSignature());
        response.setOnlineStatus(resolveOnlineStatus(user));
        response.setRemark(remark);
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
