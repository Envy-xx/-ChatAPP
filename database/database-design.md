# 即时聊天APP数据库设计

## 1. 数据库环境

本系统数据库采用 MySQL，字符集使用 `utf8mb4`，可支持中文、Emoji 以及图片消息描述等内容。

- 数据库名：`instant_chat_app`
- MySQL 用户：`root`
- MySQL 密码：`123456`
- 建库脚本：`database/schema.sql`

导入命令示例：

```bash
mysql -uroot -p123456 < database/schema.sql
```

## 2. 设计目标

数据库需要支持用户注册登录、好友管理、好友在线状态、单聊和群聊会话、文本消息、图片消息、聊天记录保存以及离线消息存储。系统采用客户端/服务器架构，客户端负责界面展示和消息收发，服务器负责身份认证、Socket 连接管理、消息转发和数据库持久化。

## 3. 数据表设计

### 3.1 用户表 users

用户表保存账号基础信息和在线状态，是登录认证、好友查询、消息发送者和接收者的基础表。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | BIGINT | 用户ID，主键 |
| account | VARCHAR(32) | 登录账号，可用于搜索好友 |
| phone | VARCHAR(20) | 手机号 |
| password_hash | VARCHAR(255) | 密码哈希值 |
| nickname | VARCHAR(50) | 用户昵称 |
| avatar_url | VARCHAR(500) | 头像地址 |
| signature | VARCHAR(120) | 个性签名 |
| location | VARCHAR(80) | 所在地 |
| online_status | ENUM | 在线状态：online、offline、busy |
| last_active_at | DATETIME | 最后活跃时间 |

说明：密码字段设计为 `password_hash`，实际开发中不保存明文密码。用户下线或 Socket 断开时更新 `online_status` 和 `last_active_at`。

### 3.2 登录状态表 user_sessions

该表保存登录令牌和设备信息，用于维持用户登录状态。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | BIGINT | 主键 |
| user_id | BIGINT | 用户ID |
| token | VARCHAR(255) | 登录令牌 |
| device_name | VARCHAR(80) | 设备名称 |
| client_type | ENUM | 客户端类型 |
| ip_address | VARCHAR(45) | 登录IP |
| expired_at | DATETIME | 过期时间 |

### 3.3 好友表 friendships

好友表保存用户之间的好友关系。为了便于查询，好友关系采用双向记录方式：A 添加 B 成功后，表中同时保存 A->B 和 B->A 两条记录。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | BIGINT | 主键 |
| user_id | BIGINT | 当前用户ID |
| friend_id | BIGINT | 好友用户ID |
| remark | VARCHAR(50) | 好友备注 |
| status | ENUM | active、blocked、deleted |
| created_at | DATETIME | 添加时间 |

### 3.4 好友申请表 friend_requests

该表记录添加好友的申请流程。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | BIGINT | 主键 |
| requester_id | BIGINT | 申请人ID |
| receiver_id | BIGINT | 接收人ID |
| message | VARCHAR(120) | 申请说明 |
| status | ENUM | pending、accepted、rejected、expired |
| handled_at | DATETIME | 处理时间 |

### 3.5 会话表 conversations

会话表统一保存单聊和群聊信息。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | BIGINT | 会话ID |
| type | ENUM | private 表示单聊，group 表示群聊 |
| title | VARCHAR(80) | 群聊名称或会话标题 |
| avatar_url | VARCHAR(500) | 群头像或会话头像 |
| owner_id | BIGINT | 群主ID |
| last_message_id | BIGINT | 最后一条消息ID |
| last_message_at | DATETIME | 最后消息时间 |

说明：客户端消息列表可通过该表和会话成员表快速查询最近聊天、最后消息和未读数。

### 3.6 会话成员表 conversation_members

该表保存会话中的成员、角色和未读数量。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | BIGINT | 主键 |
| conversation_id | BIGINT | 会话ID |
| user_id | BIGINT | 成员用户ID |
| role | ENUM | owner、admin、member |
| muted | TINYINT | 是否消息免打扰 |
| unread_count | INT | 未读消息数 |
| last_read_message_id | BIGINT | 最后已读消息ID |
| joined_at | DATETIME | 加入时间 |
| left_at | DATETIME | 退出时间 |

### 3.7 消息表 messages

消息表是聊天记录保存和离线消息处理的核心表。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | BIGINT | 消息ID |
| conversation_id | BIGINT | 会话ID |
| sender_id | BIGINT | 发送者ID |
| receiver_id | BIGINT | 单聊接收者ID |
| message_type | ENUM | text、image、system |
| content | TEXT | 文本消息内容 |
| media_url | VARCHAR(500) | 图片资源地址 |
| status | ENUM | sent、delivered、read、recalled、failed |
| is_offline | TINYINT | 发送时接收方是否离线 |
| sent_at | DATETIME | 发送时间 |
| delivered_at | DATETIME | 送达时间 |
| read_at | DATETIME | 已读时间 |

说明：文本消息保存到 `content`，图片消息保存到 `media_url`。当接收方离线时，消息仍写入该表并设置 `is_offline=1`，用户上线后服务器查询未送达消息并推送给客户端。

### 3.8 消息回执表 message_receipts

该表记录每个接收用户对每条消息的送达和已读状态，尤其适合群聊场景。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | BIGINT | 主键 |
| message_id | BIGINT | 消息ID |
| user_id | BIGINT | 接收用户ID |
| delivered_at | DATETIME | 送达时间 |
| read_at | DATETIME | 已读时间 |

## 4. 主要业务流程

### 4.1 用户注册

用户提交账号、手机号、昵称和密码后，服务器校验账号和手机号是否重复。校验通过后，对密码进行加密处理，将用户信息写入 `users` 表。

### 4.2 用户登录

用户登录成功后，服务器生成登录令牌写入 `user_sessions` 表，并把 `users.online_status` 更新为 `online`。客户端建立 Socket 连接后，服务器维护用户ID与连接对象的映射。

### 4.3 添加好友

用户搜索账号或昵称后发送好友申请，服务器写入 `friend_requests` 表。对方同意后，系统向 `friendships` 表写入双向好友记录。

### 4.4 发送实时消息

发送方通过 Socket 发送文本或图片消息，服务器先将消息写入 `messages` 表，再判断接收方是否在线。若在线，服务器立即转发消息并更新送达状态；若离线，则保留为离线消息，等待用户上线后再推送。

### 4.5 查询聊天记录

客户端进入聊天页面时，根据 `conversation_id` 分页查询 `messages` 表，按 `sent_at` 升序展示历史消息。用户查看会话后，服务器更新 `conversation_members.last_read_message_id` 和 `unread_count`。

## 5. 数据库关系说明

- `users` 与 `friendships`：一对多，一个用户可以拥有多个好友关系。
- `users` 与 `messages`：一对多，一个用户可以发送多条消息。
- `conversations` 与 `messages`：一对多，一个会话包含多条消息。
- `conversations` 与 `conversation_members`：一对多，一个会话包含多个成员。
- `messages` 与 `message_receipts`：一对多，一条消息可以对应多个用户回执。

