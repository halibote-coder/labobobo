-- 站内信表
CREATE TABLE IF NOT EXISTS `messages` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `sender_id` INT NOT NULL COMMENT '发送者用户ID',
  `receiver_id` INT NOT NULL COMMENT '接收者用户ID',
  `subject` VARCHAR(255) NOT NULL COMMENT '消息主题',
  `content` TEXT NOT NULL COMMENT '消息内容',
  `is_read` TINYINT(1) DEFAULT 0 COMMENT '是否已读：0-未读，1-已读',
  `is_deleted_by_sender` TINYINT(1) DEFAULT 0 COMMENT '发送者是否删除：0-未删除，1-已删除',
  `is_deleted_by_receiver` TINYINT(1) DEFAULT 0 COMMENT '接收者是否删除：0-未删除，1-已删除',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `read_at` TIMESTAMP NULL COMMENT '阅读时间',
  INDEX `idx_sender_id` (`sender_id`),
  INDEX `idx_receiver_id` (`receiver_id`),
  INDEX `idx_is_read` (`is_read`),
  INDEX `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='站内信表';