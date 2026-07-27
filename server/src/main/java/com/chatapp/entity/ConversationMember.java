package com.chatapp.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("conversation_members")
public class ConversationMember {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long conversationId;

    private Long userId;

    private String role;

    private String groupRemark;

    private String memberNickname;

    private Boolean muted;

    private Integer unreadCount;

    private Long lastReadMessageId;

    private LocalDateTime joinedAt;

    private LocalDateTime leftAt;
}
