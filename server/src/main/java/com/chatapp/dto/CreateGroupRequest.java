package com.chatapp.dto;

import lombok.Data;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Size;
import java.util.List;

@Data
public class CreateGroupRequest {

    @NotBlank
    @Size(max = 80)
    private String title;

    @Size(max = 500)
    private String avatarUrl;

    private List<Long> memberIds;
}
