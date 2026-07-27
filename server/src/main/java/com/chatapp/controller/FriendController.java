package com.chatapp.controller;

import com.chatapp.common.Result;
import com.chatapp.dto.AddFriendRequest;
import com.chatapp.dto.FriendRequestResponse;
import com.chatapp.dto.FriendResponse;
import com.chatapp.service.FriendService;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import javax.validation.Valid;
import java.util.List;

@Validated
@RestController
@RequestMapping("/api/friends")
public class FriendController {

    private final FriendService friendService;

    public FriendController(FriendService friendService) {
        this.friendService = friendService;
    }

    @GetMapping
    public Result<List<FriendResponse>> listFriends() {
        return Result.success(friendService.listFriends());
    }

    @GetMapping("/search")
    public Result<FriendResponse> searchUser(@RequestParam String keyword) {
        return Result.success(friendService.searchUser(keyword));
    }

    @PostMapping
    public Result<Void> addFriend(@Valid @RequestBody AddFriendRequest request) {
        friendService.addFriend(request.getFriendId());
        return Result.success("好友申请已发送");
    }

    @GetMapping("/requests")
    public Result<List<FriendRequestResponse>> listRequests() {
        return Result.success(friendService.listPendingRequests());
    }

    @PostMapping("/requests/{requestId}/accept")
    public Result<Void> acceptRequest(@PathVariable Long requestId) {
        friendService.acceptFriendRequest(requestId);
        return Result.success("已同意");
    }

    @PostMapping("/requests/{requestId}/reject")
    public Result<Void> rejectRequest(@PathVariable Long requestId) {
        friendService.rejectFriendRequest(requestId);
        return Result.success("已拒绝");
    }

    @DeleteMapping("/{friendId}")
    public Result<Void> deleteFriend(@PathVariable Long friendId) {
        friendService.deleteFriend(friendId);
        return Result.success("删除成功");
    }
}
