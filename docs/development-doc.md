# 即时聊天APP开发文档

## 1. 开发目标

本项目先实现一个简单可运行的即时聊天APP，优先满足课程设计核心要求：

- 用户注册、登录
- 好友列表、添加好友、删除好友
- 单聊文本消息实时收发
- 聊天记录保存
- 离线消息上线后接收
- 图片消息基础发送与展示

第一阶段不追求复杂功能，先让客户端、Java 服务端、MySQL 数据库三部分跑通，形成完整闭环。后续再逐步完善群聊、消息已读、图片压缩、消息撤回、性能优化和界面细节。

## 2. 技术选型

### 2.1 客户端

客户端使用当前项目已有的 uni-app 页面。

- 框架：uni-app / Vue
- 页面：登录、注册、消息列表、聊天页、联系人、添加好友、群聊、个人信息
- 通信方式：HTTP 接口 + WebSocket 实时消息

### 2.2 服务端

服务端选用 Java，建议使用 Spring Boot 快速搭建。

- JDK：Java 17 或 Java 8
- Spring Boot：后端主框架
- Spring Web：提供注册、登录、好友、消息记录等 HTTP 接口
- Spring WebSocket：实现实时聊天和在线状态推送
- MyBatis-Plus：简化 MySQL 表操作
- MySQL Connector/J：连接 MySQL 数据库
- Sa-Token 或 JWT：实现登录令牌和接口鉴权
- BCrypt：加密用户密码
- Lombok：减少实体类样板代码

### 2.3 数据库

数据库使用 MySQL。

```text
host: 127.0.0.1
port: 3306
database: instant_chat_app
user: root
password: 123456
```

建库脚本：

```bash
mysql -uroot -p123456 < database/schema.sql
```

## 3. 项目目录规划

当前项目已经包含 uni-app 前端页面。后续建议新增 `server` 目录作为 Java 后端项目。

```text
即时聊天APP/
  pages/                         # uni-app 页面
  static/                        # 静态资源
  database/
    schema.sql                   # MySQL 建表脚本
    database-design.md           # 数据库设计说明
  docs/
    development-doc.md           # 开发文档
  server/
    pom.xml                      # Maven 依赖配置
    src/main/java/com/chatapp/
      ChatAppApplication.java    # Spring Boot 启动类
      config/
        WebSocketConfig.java     # WebSocket 配置
        WebMvcConfig.java        # 静态资源映射、跨域配置
      controller/
        AuthController.java      # 注册登录接口
        FriendController.java    # 好友接口
        MessageController.java   # 消息接口
        UploadController.java    # 图片上传接口
      entity/
        User.java
        Friendship.java
        Conversation.java
        ConversationMember.java
        Message.java
      mapper/
        UserMapper.java
        FriendshipMapper.java
        ConversationMapper.java
        ConversationMemberMapper.java
        MessageMapper.java
      service/
        AuthService.java
        FriendService.java
        MessageService.java
        WebSocketSessionService.java
      websocket/
        ChatWebSocketHandler.java
        WebSocketAuthInterceptor.java
      common/
        Result.java              # 统一响应结构
        JwtUtil.java             # 登录令牌工具
    src/main/resources/
      application.yml            # 服务配置
      mapper/                    # XML SQL 文件，可选
    uploads/                     # 图片消息上传目录
```

## 4. 最小可用版本功能范围

### 4.1 第一阶段：基础后端和登录注册

目标：客户端可以调用真实接口完成注册和登录。

需要实现：

- 创建 Spring Boot 后端项目
- 配置 MySQL 连接
- 配置 MyBatis-Plus
- 实现注册接口
- 实现登录接口
- 登录成功后返回 `token` 和用户信息
- 客户端保存 `token`

暂不实现：

- 手机验证码
- 找回密码
- 多设备登录管理
- 复杂权限系统

### 4.2 第二阶段：好友管理

目标：用户可以查看好友列表，并能通过账号添加好友。

需要实现：

- 查询好友列表
- 搜索用户
- 添加好友
- 删除好友
- 返回好友在线状态

简化处理：

- 第一版添加好友可以直接建立好友关系
- 后续再补好友申请、同意、拒绝流程

### 4.3 第三阶段：实时文本聊天

目标：两个在线用户可以实时收发文本消息。

需要实现：

- 客户端登录后建立 WebSocket 连接
- 服务端保存 `userId -> WebSocketSession` 映射
- 发送消息时先写入 `messages` 表
- 接收方在线时立即推送消息
- 接收方离线时保存为离线消息
- 更新会话最后一条消息和未读数

简化处理：

- 第一版只做单聊
- 群聊页面先保留展示，后续再对接真实群聊接口

### 4.4 第四阶段：聊天记录和离线消息

目标：刷新或重新进入聊天页面时，能看到历史消息；接收方离线后上线能收到未送达消息。

需要实现：

- 查询指定会话的历史消息
- 用户上线时查询离线消息
- 推送离线消息给客户端
- 推送成功后更新消息送达状态
- 进入聊天页后清空该会话未读数

### 4.5 第五阶段：图片消息

目标：用户可以发送图片消息，并在聊天页面展示。

需要实现：

- 客户端选择图片
- 上传图片到 Java 服务端
- 服务端保存图片到 `server/uploads`
- 返回图片访问地址
- 使用 WebSocket 发送图片消息
- 消息表保存 `message_type=image` 和 `media_url`

后续完善：

- 图片大小限制
- 图片压缩
- 图片格式校验
- 云存储或对象存储

## 5. HTTP 接口设计

接口统一前缀：

```text
http://127.0.0.1:8080/api
```

除注册、登录外，其余接口需要在请求头携带：

```text
Authorization: Bearer <token>
```

### 5.1 注册

```http
POST /api/auth/register
```

请求参数：

```json
{
  "account": "chat_demo",
  "phone": "13800000000",
  "password": "123456",
  "nickname": "我睡觉的时候不困",
  "avatarUrl": "https://dummyimage.com/140x140/f1f1f1/222&text=Me"
}
```

返回结果：

```json
{
  "code": 0,
  "message": "注册成功"
}
```

### 5.2 登录

```http
POST /api/auth/login
```

请求参数：

```json
{
  "account": "chat_demo",
  "password": "123456"
}
```

返回结果：

```json
{
  "code": 0,
  "message": "登录成功",
  "data": {
    "token": "jwt-token",
    "user": {
      "id": 1,
      "account": "chat_demo",
      "nickname": "我睡觉的时候不困",
      "avatarUrl": "https://dummyimage.com/140x140/f1f1f1/222&text=Me"
    }
  }
}
```

### 5.3 查询好友列表

```http
GET /api/friends
```

返回结果：

```json
{
  "code": 0,
  "data": [
    {
      "id": 2,
      "account": "linxia",
      "nickname": "林小夏",
      "avatarUrl": "https://dummyimage.com/100x100/14b8a6/fff&text=林",
      "signature": "今天也要认真写前端页面",
      "onlineStatus": "online"
    }
  ]
}
```

### 5.4 搜索用户

```http
GET /api/friends/search?keyword=linxia
```

返回结果：

```json
{
  "code": 0,
  "data": {
    "id": 2,
    "account": "linxia",
    "nickname": "林小夏",
    "avatarUrl": "https://dummyimage.com/100x100/14b8a6/fff&text=林",
    "signature": "今天也要认真写前端页面"
  }
}
```

### 5.5 添加好友

第一版可以直接添加好友，后续再改为申请审核。

```http
POST /api/friends
```

请求参数：

```json
{
  "friendId": 2
}
```

返回结果：

```json
{
  "code": 0,
  "message": "添加成功"
}
```

### 5.6 删除好友

```http
DELETE /api/friends/2
```

返回结果：

```json
{
  "code": 0,
  "message": "删除成功"
}
```

### 5.7 查询消息列表

```http
GET /api/messages?conversationId=1&page=1&pageSize=20
```

返回结果：

```json
{
  "code": 0,
  "data": {
    "list": [
      {
        "id": 1,
        "conversationId": 1,
        "senderId": 2,
        "receiverId": 1,
        "messageType": "text",
        "content": "前端页面做到哪一步啦？",
        "mediaUrl": null,
        "sentAt": "2026-06-15 10:18:00"
      }
    ],
    "total": 1
  }
}
```

### 5.8 图片上传

```http
POST /api/upload/image
```

请求方式：`multipart/form-data`

字段名：`file`

返回结果：

```json
{
  "code": 0,
  "data": {
    "url": "http://127.0.0.1:8080/uploads/xxx.jpg"
  }
}
```

## 6. WebSocket 消息设计

WebSocket 地址：

```text
ws://127.0.0.1:8080/ws/chat?token=<token>
```

uni-app 连接示例：

```js
uni.connectSocket({
  url: `ws://127.0.0.1:8080/ws/chat?token=${uni.getStorageSync('token')}`
})
```

客户端和服务端统一使用 JSON 字符串传输消息。

### 6.1 发送消息

客户端发送：

```json
{
  "type": "message:send",
  "data": {
    "conversationId": 1,
    "receiverId": 2,
    "messageType": "text",
    "content": "你好",
    "mediaUrl": null
  }
}
```

服务端返回给发送者：

```json
{
  "type": "message:sent",
  "data": {
    "id": 10,
    "conversationId": 1,
    "senderId": 1,
    "receiverId": 2,
    "messageType": "text",
    "content": "你好",
    "mediaUrl": null,
    "sentAt": "2026-06-15 11:00:00"
  }
}
```

服务端推送给接收者：

```json
{
  "type": "message:receive",
  "data": {
    "id": 10,
    "conversationId": 1,
    "senderId": 1,
    "receiverId": 2,
    "messageType": "text",
    "content": "你好",
    "mediaUrl": null,
    "sentAt": "2026-06-15 11:00:00"
  }
}
```

### 6.2 用户上线

用户建立 WebSocket 连接后，服务端处理：

- 校验 `token`
- 获取当前用户ID
- 保存 `userId -> WebSocketSession`
- 更新 `users.online_status=online`
- 查询离线消息
- 推送 `message:offline`

### 6.3 用户下线

WebSocket 断开后，服务端处理：

- 删除用户的 WebSocket 连接
- 更新 `users.online_status=offline`
- 更新 `last_active_at`

### 6.4 离线消息推送

服务端推送：

```json
{
  "type": "message:offline",
  "data": {
    "list": [
      {
        "id": 20,
        "conversationId": 1,
        "senderId": 2,
        "receiverId": 1,
        "messageType": "text",
        "content": "你刚才不在线，这是一条离线消息",
        "sentAt": "2026-06-15 11:20:00"
      }
    ]
  }
}
```

## 7. Java 后端核心类设计

### 7.1 统一返回结果 Result

```java
public class Result<T> {
    private Integer code;
    private String message;
    private T data;
}
```

约定：

- `code=0` 表示成功
- `code=1` 表示失败
- `message` 返回提示信息
- `data` 返回业务数据

### 7.2 用户实体 User

对应数据库 `users` 表。

核心字段：

- `id`
- `account`
- `phone`
- `passwordHash`
- `nickname`
- `avatarUrl`
- `signature`
- `location`
- `onlineStatus`
- `lastActiveAt`

### 7.3 消息实体 Message

对应数据库 `messages` 表。

核心字段：

- `id`
- `conversationId`
- `senderId`
- `receiverId`
- `messageType`
- `content`
- `mediaUrl`
- `status`
- `isOffline`
- `sentAt`

### 7.4 WebSocketSessionService

负责维护在线用户连接。

核心方法：

```java
void addSession(Long userId, WebSocketSession session);
void removeSession(Long userId);
WebSocketSession getSession(Long userId);
boolean isOnline(Long userId);
void sendToUser(Long userId, Object message);
```

### 7.5 ChatWebSocketHandler

负责处理聊天消息。

核心流程：

1. 连接建立时校验 token。
2. 保存用户 WebSocket 会话。
3. 查询并推送离线消息。
4. 收到 `message:send` 后保存消息。
5. 判断接收方是否在线。
6. 在线则立即推送，不在线则标记为离线消息。
7. 连接关闭时更新用户离线状态。

## 8. 前端对接计划

### 8.1 登录页 pages/index/index.vue

当前登录页是前端跳转演示，后续改为：

- 校验账号和密码不能为空
- 调用 `/api/auth/login`
- 保存 `token` 和用户信息
- 登录成功后进入消息列表
- 登录失败时提示错误信息

### 8.2 注册页 pages/register/register.vue

当前注册页是前端提示演示，后续改为：

- 校验手机号、密码、确认密码
- 调用 `/api/auth/register`
- 注册成功后返回登录页

### 8.3 联系人页 pages/contacts/contacts.vue

当前好友数据是本地数组，后续改为：

- 页面加载时调用 `/api/friends`
- 删除好友时调用 `DELETE /api/friends/:friendId`
- 好友在线状态从接口返回

### 8.4 添加好友页 pages/add-friend/add-friend.vue

当前搜索和添加是前端演示，后续改为：

- 搜索时调用 `/api/friends/search`
- 添加时调用 `POST /api/friends`
- 添加成功后返回联系人页或提示成功

### 8.5 聊天页 pages/chat/chat.vue

当前消息是本地数组，后续改为：

- 页面加载时查询历史消息
- 建立 WebSocket 连接
- 发送文本消息时发送 `message:send`
- 接收 `message:receive` 后追加到消息列表
- 接收 `message:offline` 后批量追加离线消息
- 图片消息先调用上传接口，再发送 WebSocket 消息

## 9. 开发顺序

建议按下面顺序开发，避免一开始功能太散：

1. 导入 MySQL 数据库脚本。
2. 创建 `server` Spring Boot 后端项目。
3. 配置 `application.yml` 和 MySQL 连接。
4. 创建实体类、Mapper 和统一返回结构。
5. 实现注册、登录接口。
6. 前端登录页和注册页对接接口。
7. 实现好友列表、搜索用户、添加好友、删除好友接口。
8. 前端联系人页和添加好友页对接接口。
9. 实现 WebSocket 登录鉴权和在线状态。
10. 实现文本消息发送、保存和实时转发。
11. 前端聊天页对接 WebSocket。
12. 实现历史消息查询和未读数。
13. 实现离线消息上线推送。
14. 实现图片上传和图片消息。
15. 整理测试截图和课程设计报告。

## 10. 测试方案

### 10.1 注册登录测试

- 使用新账号注册，数据库 `users` 表应新增数据。
- 使用正确账号密码登录，应返回 `token`。
- 使用错误密码登录，应提示登录失败。

### 10.2 好友管理测试

- 搜索已存在账号，应返回用户信息。
- 添加好友后，好友列表应出现该用户。
- 删除好友后，好友列表不再显示该用户。

### 10.3 实时聊天测试

- 两个用户同时在线，A 发送消息，B 应立即收到。
- B 回复消息，A 应立即收到。
- 刷新聊天页后，历史消息仍然存在。

### 10.4 离线消息测试

- B 下线后，A 给 B 发送消息。
- 消息应保存到 `messages` 表，且 `is_offline=1`。
- B 再次上线后，应收到离线消息。

### 10.5 图片消息测试

- 选择图片并上传，接口应返回图片地址。
- 发送图片消息后，聊天页面应展示图片。
- 重新进入聊天页后，图片消息仍可展示。

## 11. 后续完善方向

第一版完成后，可以继续完善：

- 群聊创建、群成员管理、群消息转发
- 好友申请审核页面
- 消息已读、撤回、删除
- 图片压缩、预览和下载
- WebSocket 心跳检测和自动重连
- 分页加载历史消息
- 接口参数校验和统一异常处理
- 密码强度校验和登录失败次数限制
- 使用 Redis 保存在线状态，提高并发能力
- 使用对象存储保存图片，提高稳定性

