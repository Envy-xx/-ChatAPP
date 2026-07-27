package com.chatapp.dto;

import lombok.Data;

import javax.validation.constraints.NotNull;

@Data
public class AddFriendRequest {

    @NotNull
    private Long friendId;
}
