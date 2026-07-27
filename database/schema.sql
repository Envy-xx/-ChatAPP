CREATE DATABASE IF NOT EXISTS instant_chat_app
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE instant_chat_app;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS message_receipts;
DROP TABLE IF EXISTS messages;
DROP TABLE IF EXISTS group_invitations;
DROP TABLE IF EXISTS conversation_members;
DROP TABLE IF EXISTS conversations;
DROP TABLE IF EXISTS friend_requests;
DROP TABLE IF EXISTS friendships;
DROP TABLE IF EXISTS sms_codes;
DROP TABLE IF EXISTS user_sessions;
DROP TABLE IF EXISTS users;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE users (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户ID',
  account VARCHAR(32) NOT NULL COMMENT '登录账号，可用于搜索好友',
  phone VARCHAR(20) DEFAULT NULL COMMENT '手机号',
  password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希值，禁止保存明文密码',
  nickname VARCHAR(50) NOT NULL COMMENT '昵称',
  avatar_url VARCHAR(500) DEFAULT NULL COMMENT '头像地址',
  signature VARCHAR(120) DEFAULT NULL COMMENT '个性签名',
  gender VARCHAR(20) DEFAULT NULL COMMENT '性别',
  age INT UNSIGNED DEFAULT NULL COMMENT '年龄',
  location VARCHAR(80) DEFAULT NULL COMMENT '所在地',
  online_status ENUM('online', 'offline', 'busy') NOT NULL DEFAULT 'offline' COMMENT '在线状态',
  last_active_at DATETIME DEFAULT NULL COMMENT '最后活跃时间',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  deleted_at DATETIME DEFAULT NULL COMMENT '软删除时间',
  PRIMARY KEY (id),
  UNIQUE KEY uk_users_account (account),
  UNIQUE KEY uk_users_phone (phone),
  KEY idx_users_nickname (nickname),
  KEY idx_users_online_status (online_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

CREATE TABLE user_sessions (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '会话令牌ID',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '用户ID',
  token VARCHAR(255) NOT NULL COMMENT '登录令牌',
  device_name VARCHAR(80) DEFAULT NULL COMMENT '登录设备名称',
  client_type ENUM('app', 'web', 'desktop') NOT NULL DEFAULT 'app' COMMENT '客户端类型',
  ip_address VARCHAR(45) DEFAULT NULL COMMENT '登录IP',
  expired_at DATETIME NOT NULL COMMENT '过期时间',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (id),
  UNIQUE KEY uk_user_sessions_token (token),
  KEY idx_user_sessions_user_id (user_id),
  CONSTRAINT fk_user_sessions_user FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户登录状态表';

CREATE TABLE sms_codes (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '短信验证码ID',
  phone VARCHAR(20) NOT NULL COMMENT '手机号',
  scene ENUM('register', 'login', 'bind', 'reset') NOT NULL COMMENT '验证码场景',
  code VARCHAR(10) NOT NULL COMMENT '验证码',
  used TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否已使用',
  sent_at DATETIME NOT NULL COMMENT '发送时间',
  expires_at DATETIME NOT NULL COMMENT '过期时间',
  verified_at DATETIME DEFAULT NULL COMMENT '验证时间',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (id),
  KEY idx_sms_codes_phone_scene (phone, scene, sent_at),
  KEY idx_sms_codes_expires_at (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='短信验证码表';

CREATE TABLE friendships (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '好友关系ID',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '当前用户ID',
  friend_id BIGINT UNSIGNED NOT NULL COMMENT '好友用户ID',
  remark VARCHAR(50) DEFAULT NULL COMMENT '好友备注',
  status ENUM('active', 'blocked', 'deleted') NOT NULL DEFAULT 'active' COMMENT '关系状态',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '添加时间',
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (id),
  UNIQUE KEY uk_friendships_pair (user_id, friend_id),
  KEY idx_friendships_friend_id (friend_id),
  KEY idx_friendships_status (status),
  CONSTRAINT fk_friendships_user FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_friendships_friend FOREIGN KEY (friend_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='好友表';

CREATE TABLE friend_requests (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '好友申请ID',
  requester_id BIGINT UNSIGNED NOT NULL COMMENT '申请人ID',
  receiver_id BIGINT UNSIGNED NOT NULL COMMENT '接收人ID',
  message VARCHAR(120) DEFAULT NULL COMMENT '申请说明',
  status ENUM('pending', 'accepted', 'rejected', 'expired') NOT NULL DEFAULT 'pending' COMMENT '申请状态',
  handled_at DATETIME DEFAULT NULL COMMENT '处理时间',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '申请时间',
  PRIMARY KEY (id),
  UNIQUE KEY uk_friend_requests_pending (requester_id, receiver_id, status),
  KEY idx_friend_requests_receiver (receiver_id, status, created_at),
  CONSTRAINT fk_friend_requests_requester FOREIGN KEY (requester_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_friend_requests_receiver FOREIGN KEY (receiver_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='好友申请表';

CREATE TABLE conversations (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '会话ID',
  type ENUM('private', 'group') NOT NULL DEFAULT 'private' COMMENT '会话类型',
  title VARCHAR(80) DEFAULT NULL COMMENT '群聊名称或会话标题',
  avatar_url VARCHAR(500) DEFAULT NULL COMMENT '群头像或会话头像',
  owner_id BIGINT UNSIGNED DEFAULT NULL COMMENT '群主ID，单聊为空',
  last_message_id BIGINT UNSIGNED DEFAULT NULL COMMENT '最后一条消息ID',
  last_message_at DATETIME DEFAULT NULL COMMENT '最后消息时间',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (id),
  KEY idx_conversations_type (type),
  KEY idx_conversations_last_message_at (last_message_at),
  KEY idx_conversations_owner (owner_id),
  CONSTRAINT fk_conversations_owner FOREIGN KEY (owner_id) REFERENCES users (id)
    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='会话表';

CREATE TABLE conversation_members (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '会话成员ID',
  conversation_id BIGINT UNSIGNED NOT NULL COMMENT '会话ID',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '成员用户ID',
  role ENUM('owner', 'admin', 'member') NOT NULL DEFAULT 'member' COMMENT '成员角色',
  group_remark VARCHAR(80) DEFAULT NULL COMMENT '我给群聊设置的备注',
  member_nickname VARCHAR(50) DEFAULT NULL COMMENT '群内昵称',
  muted TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否消息免打扰',
  unread_count INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '未读消息数',
  last_read_message_id BIGINT UNSIGNED DEFAULT NULL COMMENT '最后已读消息ID',
  joined_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '加入时间',
  left_at DATETIME DEFAULT NULL COMMENT '退出时间',
  PRIMARY KEY (id),
  UNIQUE KEY uk_conversation_members_user (conversation_id, user_id),
  KEY idx_conversation_members_user (user_id, left_at),
  CONSTRAINT fk_conversation_members_conversation FOREIGN KEY (conversation_id) REFERENCES conversations (id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_conversation_members_user FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='会话成员表';

CREATE TABLE group_invitations (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '群邀请ID',
  conversation_id BIGINT UNSIGNED NOT NULL COMMENT '群聊会话ID',
  inviter_id BIGINT UNSIGNED NOT NULL COMMENT '邀请人ID',
  invitee_id BIGINT UNSIGNED NOT NULL COMMENT '被邀请人ID',
  status ENUM('pending', 'accepted', 'approved', 'rejected') NOT NULL DEFAULT 'pending' COMMENT '邀请状态',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  handled_at DATETIME DEFAULT NULL COMMENT '处理时间',
  PRIMARY KEY (id),
  UNIQUE KEY uk_group_invitations_pending (conversation_id, invitee_id, status),
  KEY idx_group_invitations_invitee (invitee_id, status, created_at),
  CONSTRAINT fk_group_invitations_conversation FOREIGN KEY (conversation_id) REFERENCES conversations (id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_group_invitations_inviter FOREIGN KEY (inviter_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_group_invitations_invitee FOREIGN KEY (invitee_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='群聊邀请表';

CREATE TABLE messages (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '消息ID',
  conversation_id BIGINT UNSIGNED NOT NULL COMMENT '会话ID',
  sender_id BIGINT UNSIGNED NOT NULL COMMENT '发送者ID',
  receiver_id BIGINT UNSIGNED DEFAULT NULL COMMENT '单聊接收者ID，群聊为空',
  message_type ENUM('text', 'image', 'video', 'file', 'system') NOT NULL DEFAULT 'text' COMMENT '消息类型',
  content TEXT COMMENT '文本消息内容',
  media_url VARCHAR(500) DEFAULT NULL COMMENT '图片等媒体资源地址',
  media_size INT UNSIGNED DEFAULT NULL COMMENT '媒体文件大小，单位字节',
  status ENUM('sent', 'delivered', 'read', 'recalled', 'failed') NOT NULL DEFAULT 'sent' COMMENT '消息状态',
  is_offline TINYINT(1) NOT NULL DEFAULT 0 COMMENT '发送时接收方是否离线',
  sent_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '发送时间',
  delivered_at DATETIME DEFAULT NULL COMMENT '送达时间',
  read_at DATETIME DEFAULT NULL COMMENT '已读时间',
  recalled_at DATETIME DEFAULT NULL COMMENT '撤回时间',
  PRIMARY KEY (id),
  KEY idx_messages_conversation_time (conversation_id, sent_at),
  KEY idx_messages_receiver_offline (receiver_id, is_offline, delivered_at),
  KEY idx_messages_sender (sender_id, sent_at),
  CONSTRAINT fk_messages_conversation FOREIGN KEY (conversation_id) REFERENCES conversations (id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_messages_sender FOREIGN KEY (sender_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_messages_receiver FOREIGN KEY (receiver_id) REFERENCES users (id)
    ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='消息表';

ALTER TABLE conversations
  ADD CONSTRAINT fk_conversations_last_message FOREIGN KEY (last_message_id) REFERENCES messages (id)
  ON DELETE SET NULL ON UPDATE CASCADE;

CREATE TABLE message_receipts (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '消息回执ID',
  message_id BIGINT UNSIGNED NOT NULL COMMENT '消息ID',
  user_id BIGINT UNSIGNED NOT NULL COMMENT '接收用户ID',
  delivered_at DATETIME DEFAULT NULL COMMENT '送达时间',
  read_at DATETIME DEFAULT NULL COMMENT '已读时间',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (id),
  UNIQUE KEY uk_message_receipts_user (message_id, user_id),
  KEY idx_message_receipts_user_unread (user_id, read_at),
  CONSTRAINT fk_message_receipts_message FOREIGN KEY (message_id) REFERENCES messages (id)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_message_receipts_user FOREIGN KEY (user_id) REFERENCES users (id)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='消息回执表';

INSERT INTO users (id, account, phone, password_hash, nickname, avatar_url, signature, location, online_status, last_active_at)
VALUES
  (1, 'chat_demo', '13800000000', '$2a$10$demo.password.hash.replace.in.server', '我睡觉的时候不困', 'https://dummyimage.com/140x140/f1f1f1/222&text=Me', '热爱前端，正在开发即时聊天APP', '湖南 长沙', 'online', NOW()),
  (2, 'linxia', '13800000001', '$2a$10$demo.password.hash.replace.in.server', '林小夏', 'https://dummyimage.com/100x100/14b8a6/fff&text=林', '今天也要认真写前端页面', '湖南 长沙', 'online', NOW()),
  (3, 'zhou', '13800000002', '$2a$10$demo.password.hash.replace.in.server', '周同学', 'https://dummyimage.com/100x100/60a5fa/fff&text=周', 'Socket 模块调试中', '湖南 长沙', 'online', NOW()),
  (4, 'chenchen', '13800000003', '$2a$10$demo.password.hash.replace.in.server', '陈晨', 'https://dummyimage.com/100x100/f97316/fff&text=陈', '离线消息稍后接收', '湖南 长沙', 'offline', DATE_SUB(NOW(), INTERVAL 2 HOUR));

INSERT INTO friendships (user_id, friend_id, remark, status)
VALUES
  (1, 2, '林小夏', 'active'),
  (2, 1, '我睡觉的时候不困', 'active'),
  (1, 3, '周同学', 'active'),
  (3, 1, '我睡觉的时候不困', 'active'),
  (1, 4, '陈晨', 'active'),
  (4, 1, '我睡觉的时候不困', 'active');

INSERT INTO conversations (id, type, title, avatar_url, owner_id, last_message_at)
VALUES
  (1, 'private', NULL, NULL, NULL, NOW()),
  (2, 'group', '即时聊天APP项目组', 'https://dummyimage.com/120x120/14b8a6/ffffff&text=IM', 1, NOW());

INSERT INTO conversation_members (conversation_id, user_id, role, unread_count)
VALUES
  (1, 1, 'member', 0),
  (1, 2, 'member', 1),
  (2, 1, 'owner', 0),
  (2, 2, 'member', 0),
  (2, 3, 'member', 2),
  (2, 4, 'member', 2);

INSERT INTO messages (id, conversation_id, sender_id, receiver_id, message_type, content, media_url, status, is_offline, sent_at, delivered_at)
VALUES
  (1, 1, 2, 1, 'text', '前端页面做到哪一步啦？', NULL, 'read', 0, DATE_SUB(NOW(), INTERVAL 4 MINUTE), DATE_SUB(NOW(), INTERVAL 4 MINUTE)),
  (2, 1, 1, 2, 'text', '登录、消息、好友、群聊、我的页面都在做，只展示前端。', NULL, 'delivered', 0, DATE_SUB(NOW(), INTERVAL 3 MINUTE), DATE_SUB(NOW(), INTERVAL 3 MINUTE)),
  (3, 1, 2, 1, 'text', '记得做图片消息和聊天记录展示。', NULL, 'read', 0, DATE_SUB(NOW(), INTERVAL 2 MINUTE), DATE_SUB(NOW(), INTERVAL 2 MINUTE)),
  (4, 1, 1, 2, 'image', NULL, 'https://dummyimage.com/360x240/bae6fd/0369a1&text=Image+Message', 'sent', 0, DATE_SUB(NOW(), INTERVAL 1 MINUTE), NULL),
  (5, 2, 1, NULL, 'text', '今天先完成数据库设计和接口字段。', NULL, 'sent', 1, NOW(), NULL);

UPDATE conversations
SET last_message_id = 4, last_message_at = (SELECT sent_at FROM messages WHERE id = 4)
WHERE id = 1;

UPDATE conversations
SET last_message_id = 5, last_message_at = (SELECT sent_at FROM messages WHERE id = 5)
WHERE id = 2;
