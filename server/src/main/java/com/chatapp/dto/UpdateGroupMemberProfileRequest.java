package com.chatapp.dto;

import lombok.Data;

import javax.validation.constraints.Size;

@Data
public class UpdateGroupMemberProfileRequest {

    @Size(max = 80)
    private String groupRemark;

    @Size(max = 50)
    private String memberNickname;
}
