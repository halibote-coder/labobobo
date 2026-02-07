-- 话题标签表
CREATE TABLE IF NOT EXISTS `mood_topics` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `mood_id` int(11) NOT NULL COMMENT '动态ID',
  `topic` varchar(100) NOT NULL COMMENT '话题名称',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_mood_id` (`mood_id`),
  KEY `idx_topic` (`topic`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='动态话题标签表';

-- @提及表
CREATE TABLE IF NOT EXISTS `mood_mentions` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `mood_id` int(11) NOT NULL COMMENT '动态ID',
  `mentioned_user_id` int(11) NOT NULL COMMENT '被提及的用户ID',
  `mentioning_user_id` int(11) NOT NULL COMMENT '提及者用户ID',
  `is_notified` tinyint(1) DEFAULT '0' COMMENT '是否已通知：0-未通知，1-已通知',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_mood_id` (`mood_id`),
  KEY `idx_mentioned_user_id` (`mentioned_user_id`),
  KEY `idx_mentioning_user_id` (`mentioning_user_id`),
  KEY `idx_is_notified` (`is_notified`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='动态@提及表';

-- 修改mood表，添加话题和提及字段
ALTER TABLE `mood` 
ADD COLUMN `topics` text CHARACTER SET utf8mb4 NULL COMMENT '话题标签JSON数组' AFTER `content`,
ADD COLUMN `mentions` text CHARACTER SET utf8mb4 NULL COMMENT '@提及用户ID数组' AFTER `topics`;
