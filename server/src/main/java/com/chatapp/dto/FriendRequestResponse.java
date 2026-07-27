package com.chatapp.dto;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class FriendRequestResponse {
    private Long id;
    private Long requesterId;
    private String requesterName;
    private String requesterAccount;
    private String requesterAvatarUrl;
    private String message;
    private String status;
    private LocalDateTime createdAt;
}
