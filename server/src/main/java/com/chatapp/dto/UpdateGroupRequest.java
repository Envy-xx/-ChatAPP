package com.chatapp.dto;

import lombok.Data;

import javax.validation.constraints.Size;

@Data
public class UpdateGroupRequest {

    @Size(max = 80)
    private String title;

    @Size(max = 500)
    private String avatarUrl;
}
