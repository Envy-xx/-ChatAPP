package com.chatapp.dto;

import lombok.Data;

import javax.validation.constraints.Size;

@Data
public class UpdateProfileRequest {

    @Size(max = 50)
    private String nickname;

    @Size(max = 500)
    private String avatarUrl;

    @Size(max = 120)
    private String signature;

    @Size(max = 20)
    private String gender;

    private Integer age;

    @Size(max = 80)
    private String location;
}
