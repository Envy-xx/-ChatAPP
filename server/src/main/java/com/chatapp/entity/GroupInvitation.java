package com.chatapp.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("group_invitations")
public class GroupInvitation {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long conversationId;

    private Long inviterId;

    private Long inviteeId;

    private String status;

    private LocalDateTime createdAt;

    private LocalDateTime handledAt;
}
