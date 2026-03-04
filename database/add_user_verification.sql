-- 添加用户认证字段
ALTER TABLE `users` ADD COLUMN `is_verified` TINYINT(1) DEFAULT 0 COMMENT '是否已认证 0-未认证 1-已认证' AFTER `email_verified`;

-- 更新现有用户的认证状态（示例：将用户ID为1的用户设为已认证）
UPDATE `users` SET `is_verified` = 1 WHERE `id` = 1;
