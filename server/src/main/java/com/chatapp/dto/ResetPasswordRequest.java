package com.chatapp.dto;

import lombok.Data;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Pattern;
import javax.validation.constraints.Size;

@Data
public class ResetPasswordRequest {

    @NotBlank
    @Pattern(regexp = "^1\\d{10}$", message = "请输入正确手机号")
    private String phone;

    @NotBlank
    private String code;

    @NotBlank
    @Size(min = 6, max = 32)
    private String newPassword;
}
