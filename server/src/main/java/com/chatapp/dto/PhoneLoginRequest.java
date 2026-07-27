package com.chatapp.dto;

import lombok.Data;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Pattern;

@Data
public class PhoneLoginRequest {

    @NotBlank
    @Pattern(regexp = "^1\\d{10}$", message = "请输入正确手机号")
    private String phone;

    @NotBlank
    private String code;
}
