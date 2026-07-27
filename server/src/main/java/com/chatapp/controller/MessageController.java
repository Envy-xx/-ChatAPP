package com.chatapp.controller;

import com.chatapp.common.BusinessException;
import com.chatapp.common.Result;
import com.chatapp.common.UserContext;
import com.chatapp.dto.MessageHistoryResponse;
import com.chatapp.service.MessageService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/messages")
public class MessageController {

    private final MessageService messageService;

    public MessageController(MessageService messageService) {
        this.messageService = messageService;
    }

    @GetMapping("/history")
    public Result<MessageHistoryResponse> history(
            @RequestParam(required = false) Long conversationId,
            @RequestParam(required = false) Long friendId,
            @RequestParam(defaultValue = "1") Integer page,
            @RequestParam(defaultValue = "50") Integer pageSize) {
        Long userId = currentUserId();
        return Result.success(messageService.listHistory(userId, conversationId, friendId, page, pageSize));
    }

    @PostMapping("/read")
    public Result<Void> markRead(@RequestParam Long conversationId) {
        messageService.markRead(currentUserId(), conversationId);
        return Result.success("已读");
    }

    private Long currentUserId() {
        Long userId = UserContext.getUserId();
        if (userId == null) {
            throw new BusinessException("请先登录");
        }
        return userId;
    }
}
