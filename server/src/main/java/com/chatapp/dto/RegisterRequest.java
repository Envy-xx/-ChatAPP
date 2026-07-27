package com.chatapp.dto;

import lombok.Data;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Pattern;
import javax.validation.constraints.Size;

@Data
public class RegisterRequest {

    @NotBlank
    @Size(max = 32)
    private String account;

    @NotBlank
    @Pattern(regexp = "^1\\d{10}$", message = "请输入正确手机号")
    private String phone;

    @NotBlank
    private String smsCode;

    @NotBlank
    @Size(min = 6, max = 32)
    private String password;

    @NotBlank
    @Size(max = 50)
    private String nickname;

    @Size(max = 500)
    private String avatarUrl;
}
