package com.chatapp.dto;

import lombok.Data;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Size;

@Data
public class SendMessageRequest {

    private Long conversationId;

    private Long receiverId;

    @NotBlank
    private String messageType;

    @Size(max = 5000)
    private String content;

    @Size(max = 500)
    private String mediaUrl;

    private Integer mediaSize;
}
