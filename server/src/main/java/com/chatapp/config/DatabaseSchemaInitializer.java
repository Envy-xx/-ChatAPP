package com.chatapp.config;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;
import org.springframework.boot.ApplicationRunner;
import org.springframework.context.annotation.Bean;

@Component
public class DatabaseSchemaInitializer {

    private final JdbcTemplate jdbcTemplate;

    public DatabaseSchemaInitializer(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Bean
    public ApplicationRunner initializeDatabaseSchema() {
        return args -> {
            addColumnIfMissing("users", "gender", "ALTER TABLE users ADD COLUMN gender VARCHAR(20) DEFAULT NULL COMMENT '性别' AFTER signature");
            addColumnIfMissing("users", "age", "ALTER TABLE users ADD COLUMN age INT UNSIGNED DEFAULT NULL COMMENT '年龄' AFTER gender");
            addColumnIfMissing("conversation_members", "group_remark", "ALTER TABLE conversation_members ADD COLUMN group_remark VARCHAR(80) DEFAULT NULL COMMENT '我给群聊设置的备注' AFTER role");
            addColumnIfMissing("conversation_members", "member_nickname", "ALTER TABLE conversation_members ADD COLUMN member_nickname VARCHAR(50) DEFAULT NULL COMMENT '群内昵称' AFTER group_remark");
            createSmsCodesTableIfMissing();
            allowApprovedGroupInvitationStatus();
            allowAttachmentMessageTypes();
        };
    }

    private void addColumnIfMissing(String tableName, String columnName, String ddl) {
        Integer count = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = ? AND COLUMN_NAME = ?",
                Integer.class,
                tableName,
                columnName);
        if (count == null || count == 0) {
            jdbcTemplate.execute(ddl);
        }
    }

    private void allowApprovedGroupInvitationStatus() {
        String columnType = jdbcTemplate.queryForObject(
                "SELECT COLUMN_TYPE FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'group_invitations' AND COLUMN_NAME = 'status'",
                String.class);
        if (columnType != null && !columnType.contains("'approved'")) {
            jdbcTemplate.execute("ALTER TABLE group_invitations MODIFY status ENUM('pending', 'accepted', 'approved', 'rejected') NOT NULL DEFAULT 'pending' COMMENT '邀请状态'");
        }
    }

    private void allowAttachmentMessageTypes() {
        String columnType = jdbcTemplate.queryForObject(
                "SELECT COLUMN_TYPE FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'messages' AND COLUMN_NAME = 'message_type'",
                String.class);
        if (columnType != null && (!columnType.contains("'video'") || !columnType.contains("'file'"))) {
            jdbcTemplate.execute("ALTER TABLE messages MODIFY message_type ENUM('text', 'image', 'video', 'file', 'system') NOT NULL DEFAULT 'text' COMMENT '消息类型'");
        }
    }

    private void createSmsCodesTableIfMissing() {
        jdbcTemplate.execute("CREATE TABLE IF NOT EXISTS sms_codes ("
                + "id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '短信验证码ID',"
                + "phone VARCHAR(20) NOT NULL COMMENT '手机号',"
                + "scene ENUM('register', 'login', 'bind', 'reset') NOT NULL COMMENT '验证码场景',"
                + "code VARCHAR(10) NOT NULL COMMENT '验证码',"
                + "used TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否已使用',"
                + "sent_at DATETIME NOT NULL COMMENT '发送时间',"
                + "expires_at DATETIME NOT NULL COMMENT '过期时间',"
                + "verified_at DATETIME DEFAULT NULL COMMENT '验证时间',"
                + "created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',"
                + "PRIMARY KEY (id),"
                + "KEY idx_sms_codes_phone_scene (phone, scene, sent_at),"
                + "KEY idx_sms_codes_expires_at (expires_at)"
                + ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='短信验证码表'");
    }
}
