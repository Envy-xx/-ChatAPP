package com.chatapp.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.chatapp.common.BusinessException;
import com.chatapp.common.UserContext;
import com.chatapp.dto.FriendRequestResponse;
import com.chatapp.dto.FriendResponse;
import com.chatapp.entity.FriendRequest;
import com.chatapp.entity.Friendship;
import com.chatapp.entity.User;
import com.chatapp.mapper.FriendRequestMapper;
import com.chatapp.mapper.FriendshipMapper;
import com.chatapp.mapper.UserMapper;
import com.chatapp.service.FriendService;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

@Service
public class FriendServiceImpl implements FriendService {

    private final UserMapper userMapper;
    private final FriendshipMapper friendshipMapper;
    private final FriendRequestMapper friendRequestMapper;

    public FriendServiceImpl(UserMapper userMapper, FriendshipMapper friendshipMapper, FriendRequestMapper friendRequestMapper) {
        this.userMapper = userMapper;
        this.friendshipMapper = friendshipMapper;
        this.friendRequestMapper = friendRequestMapper;
    }

    @Override
    public List<FriendResponse> listFriends() {
        Long userId = currentUserId();
        List<Friendship> friendships = friendshipMapper.selectList(new LambdaQueryWrapper<Friendship>()
                .eq(Friendship::getUserId, userId)
                .eq(Friendship::getStatus, "active")
                .orderByDesc(Friendship::getUpdatedAt));
        if (friendships.isEmpty()) {
            return Collections.emptyList();
        }

        List<Long> friendIds = friendships.stream().map(Friendship::getFriendId).collect(Collectors.toList());
        Map<Long, User> userMap = userMapper.selectBatchIds(friendIds).stream()
                .filter(user -> user.getDeletedAt() == null)
                .collect(Collectors.toMap(User::getId, Function.identity()));

        return friendships.stream()
                .filter(friendship -> userMap.containsKey(friendship.getFriendId()))
                .map(friendship -> FriendResponse.from(userMap.get(friendship.getFriendId()), friendship.getRemark()))
                .collect(Collectors.toList());
    }

    @Override
    public FriendResponse searchUser(String keyword) {
        String key = keyword == null ? "" : keyword.trim();
        if (key.isEmpty()) {
            throw new BusinessException("请输入搜索关键词");
        }
        User user = userMapper.selectOne(new LambdaQueryWrapper<User>()
                .isNull(User::getDeletedAt)
                .and(wrapper -> wrapper
                        .like(User::getAccount, key)
                        .or()
                        .like(User::getPhone, key)
                        .or()
                        .like(User::getNickname, key))
                .last("LIMIT 1"));
        if (user == null) {
            throw new BusinessException("未找到用户");
        }
        return FriendResponse.from(user, null);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void addFriend(Long friendId) {
        Long userId = currentUserId();
        if (userId.equals(friendId)) {
            throw new BusinessException("不能添加自己为好友");
        }
        User friend = userMapper.selectById(friendId);
        if (friend == null || friend.getDeletedAt() != null) {
            throw new BusinessException("用户不存在");
        }
        Friendship existing = findRelation(userId, friendId);
        if (existing != null && "active".equals(existing.getStatus())) {
            throw new BusinessException("已经是好友");
        }
        Long pending = friendRequestMapper.selectCount(new LambdaQueryWrapper<FriendRequest>()
                .eq(FriendRequest::getRequesterId, userId)
                .eq(FriendRequest::getReceiverId, friendId)
                .eq(FriendRequest::getStatus, "pending"));
        if (pending != null && pending > 0) {
            throw new BusinessException("好友申请已发送，等待对方处理");
        }
        Long reversePending = friendRequestMapper.selectCount(new LambdaQueryWrapper<FriendRequest>()
                .eq(FriendRequest::getRequesterId, friendId)
                .eq(FriendRequest::getReceiverId, userId)
                .eq(FriendRequest::getStatus, "pending"));
        if (reversePending != null && reversePending > 0) {
            throw new BusinessException("对方已申请添加你，请在好友申请中处理");
        }
        FriendRequest request = new FriendRequest();
        request.setRequesterId(userId);
        request.setReceiverId(friendId);
        request.setStatus("pending");
        request.setCreatedAt(LocalDateTime.now());
        friendRequestMapper.insert(request);
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void deleteFriend(Long friendId) {
        Long userId = currentUserId();
        markDeleted(userId, friendId);
        markDeleted(friendId, userId);
    }

    @Override
    public List<FriendRequestResponse> listPendingRequests() {
        Long userId = currentUserId();
        List<FriendRequest> requests = friendRequestMapper.selectList(new LambdaQueryWrapper<FriendRequest>()
                .eq(FriendRequest::getReceiverId, userId)
                .eq(FriendRequest::getStatus, "pending")
                .orderByDesc(FriendRequest::getCreatedAt));
        return requests.stream().map(this::toResponse).collect(Collectors.toList());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void acceptFriendRequest(Long requestId) {
        FriendRequest request = getPendingRequest(requestId);
        Long userId = currentUserId();
        if (!userId.equals(request.getReceiverId())) {
            throw new BusinessException("不能处理该申请");
        }
        User me = userMapper.selectById(userId);
        User requester = userMapper.selectById(request.getRequesterId());
        request.setStatus("accepted");
        request.setHandledAt(LocalDateTime.now());
        friendRequestMapper.updateById(request);
        upsertRelation(userId, requester.getId(), requester.getNickname());
        upsertRelation(requester.getId(), userId, me.getNickname());
    }

    @Override
    @Transactional(rollbackFor = Exception.class)
    public void rejectFriendRequest(Long requestId) {
        FriendRequest request = getPendingRequest(requestId);
        Long userId = currentUserId();
        if (!userId.equals(request.getReceiverId())) {
            throw new BusinessException("不能处理该申请");
        }
        request.setStatus("rejected");
        request.setHandledAt(LocalDateTime.now());
        friendRequestMapper.updateById(request);
    }

    private FriendRequestResponse toResponse(FriendRequest request) {
        User requester = userMapper.selectById(request.getRequesterId());
        FriendRequestResponse response = new FriendRequestResponse();
        response.setId(request.getId());
        response.setRequesterId(request.getRequesterId());
        response.setRequesterName(requester == null ? "未知用户" : requester.getNickname());
        response.setRequesterAccount(requester == null ? "" : requester.getAccount());
        response.setRequesterAvatarUrl(requester == null ? "" : requester.getAvatarUrl());
        response.setMessage(request.getMessage());
        response.setStatus(request.getStatus());
        response.setCreatedAt(request.getCreatedAt());
        return response;
    }

    private FriendRequest getPendingRequest(Long requestId) {
        FriendRequest request = friendRequestMapper.selectById(requestId);
        if (request == null || !"pending".equals(request.getStatus())) {
            throw new BusinessException("好友申请不存在或已处理");
        }
        return request;
    }

    private void upsertRelation(Long userId, Long friendId, String remark) {
        Friendship relation = findRelation(userId, friendId);
        if (relation == null) {
            relation = new Friendship();
            relation.setUserId(userId);
            relation.setFriendId(friendId);
            relation.setRemark(remark);
            relation.setStatus("active");
            friendshipMapper.insert(relation);
            return;
        }
        relation.setRemark(remark);
        relation.setStatus("active");
        friendshipMapper.updateById(relation);
    }

    private void markDeleted(Long userId, Long friendId) {
        Friendship relation = findRelation(userId, friendId);
        if (relation == null) return;
        relation.setStatus("deleted");
        friendshipMapper.updateById(relation);
    }

    private Friendship findRelation(Long userId, Long friendId) {
        return friendshipMapper.selectOne(new LambdaQueryWrapper<Friendship>()
                .eq(Friendship::getUserId, userId)
                .eq(Friendship::getFriendId, friendId)
                .last("LIMIT 1"));
    }

    private Long currentUserId() {
        Long userId = UserContext.getUserId();
        if (userId == null) {
            throw new BusinessException("请先登录");
        }
        return userId;
    }
}
