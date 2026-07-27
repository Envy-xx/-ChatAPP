package com.chatapp.dto;

import lombok.Data;

import javax.validation.constraints.NotBlank;

@Data
public class CurrentPhoneCodeRequest {

    @NotBlank
    private String code;
}
