package com.chatapp.dto;

import lombok.Data;

import java.util.List;

@Data
public class InviteGroupMembersRequest {

    private List<Long> memberIds;
}
