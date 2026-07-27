package com.chatapp.dto;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class ConversationResponse {

    private Long id;

    private String type;

    private String title;

    private String groupTitle;

    private String groupRemark;

    private String memberNickname;

    private String avatarUrl;

    private Long receiverId;

    private Long ownerId;

    private Boolean owner;

    private Integer memberCount;

    private String lastMessagePreview;

    private LocalDateTime lastMessageAt;

    private Integer unreadCount;

    private Boolean muted;
}
