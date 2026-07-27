package com.chatapp.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("sms_codes")
public class SmsCode {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String phone;

    private String scene;

    private String code;

    private Boolean used;

    private LocalDateTime sentAt;

    private LocalDateTime expiresAt;

    private LocalDateTime verifiedAt;

    private LocalDateTime createdAt;
}
