-- 安全扩展robot_learning表
-- 先检查表是否存在，然后删除旧表
-- 注意：如果robot_learning表已经有某些字段，ALTER TABLE会报错，但可以忽略

-- 1. 删除旧表
DROP TABLE IF EXISTS `robot_deep_learning`;
DROP TABLE IF EXISTS `robot_memory`;
DROP TABLE IF EXISTS `robot_content_templates`;

-- 2. 扩展robot_learning表（逐个添加字段，避免批量失败）

-- 添加内容摘要字段
ALTER TABLE `robot_learning` ADD COLUMN `content_summary` VARCHAR(255) DEFAULT NULL COMMENT '内容摘要';

-- 添加来源类型字段
ALTER TABLE `robot_learning` ADD COLUMN `source_type` VARCHAR(50) NOT NULL COMMENT '来源类型';

-- 添加来源ID字段
ALTER TABLE `robot_learning` ADD COLUMN `source_id` INT(11) DEFAULT NULL COMMENT '来源ID';

-- 添加目标ID字段
ALTER TABLE `robot_learning` ADD COLUMN `target_id` INT(11) DEFAULT NULL COMMENT '目标ID';

-- 添加情感字段
ALTER TABLE `robot_learning` ADD COLUMN `emotion` VARCHAR(20) DEFAULT 'neutral' COMMENT '情感标签';

-- 添加主题字段
ALTER TABLE `robot_learning` ADD COLUMN `themes` VARCHAR(255) DEFAULT NULL COMMENT '主题标签';

-- 添加重要性字段
ALTER TABLE `robot_learning` ADD COLUMN `importance` INT(11) DEFAULT 5 COMMENT '重要性';



-- 添加回忆次数字段
ALTER TABLE `robot_learning` ADD COLUMN `recall_count` INT(11) DEFAULT 0 COMMENT '回忆次数';

-- 添加最后使用时间字段
ALTER TABLE `robot_learning` ADD COLUMN `last_used_at` DATETIME DEFAULT NULL COMMENT '最后使用时间';

-- 添加最后回忆时间字段
ALTER TABLE `robot_learning` ADD COLUMN `last_recalled_at` DATETIME DEFAULT NULL COMMENT '最后回忆时间';

-- 添加学习权重字段
ALTER TABLE `robot_learning` ADD COLUMN `learning_weight` DECIMAL(3,2) DEFAULT 1.00 COMMENT '学习权重';

-- 添加适应次数字段
ALTER TABLE `robot_learning` ADD COLUMN `adaptation_count` INT(11) DEFAULT 0 COMMENT '适应次数';

-- 添加成功次数字段
ALTER TABLE `robot_learning` ADD COLUMN `success_count` INT(11) DEFAULT 0 COMMENT '成功次数';

-- 添加失败次数字段
ALTER TABLE `robot_learning` ADD COLUMN `failure_count` INT(11) DEFAULT 0 COMMENT '失败次数';

-- 添加更新时间字段
ALTER TABLE `robot_learning` ADD COLUMN `updated_at` DATETIME DEFAULT NULL COMMENT '更新时间';

-- 3. 添加索引


ALTER TABLE `robot_learning` ADD INDEX `idx_source_type` (`source_type`);
ALTER TABLE `robot_learning` ADD INDEX `idx_importance` (`importance`);
ALTER TABLE `robot_learning` ADD INDEX `idx_emotion` (`emotion`);
ALTER TABLE `robot_learning` ADD INDEX `idx_last_used_at` (`last_used_at`);
ALTER TABLE `robot_learning` ADD INDEX `idx_learning_weight` (`learning_weight`);
