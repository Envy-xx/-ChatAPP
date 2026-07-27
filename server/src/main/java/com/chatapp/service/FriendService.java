package com.chatapp.service;

import com.chatapp.dto.FriendRequestResponse;
import com.chatapp.dto.FriendResponse;

import java.util.List;

public interface FriendService {

    List<FriendResponse> listFriends();

    FriendResponse searchUser(String keyword);

    void addFriend(Long friendId);

    void deleteFriend(Long friendId);

    List<FriendRequestResponse> listPendingRequests();

    void acceptFriendRequest(Long requestId);

    void rejectFriendRequest(Long requestId);
}
