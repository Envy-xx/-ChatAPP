package com.chatapp.dto;

import lombok.Data;

import java.time.LocalDateTime;

@Data
public class GroupInvitationResponse {

    private Long id;

    private Long conversationId;

    private String groupName;

    private String groupAvatarUrl;

    private Long inviterId;

    private String inviterName;

    private String inviterAvatarUrl;

    private Long inviteeId;

    private String inviteeName;

    private String status;

    private Boolean ownerApproval;

    private LocalDateTime createdAt;
}
