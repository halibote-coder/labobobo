-- DeepSeek API响应缓存表
-- 用于存储DeepSeek接口返回的数据，避免重复调用，提高性能

CREATE TABLE IF NOT EXISTS `deepseek_api_cache` (
  `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `request_type` VARCHAR(50) NOT NULL COMMENT '请求类型：post/comment/search/analysis等',
  `request_hash` VARCHAR(64) NOT NULL COMMENT '请求内容的哈希值，用于去重',
  `request_content` TEXT NOT NULL COMMENT '请求内容（prompt）',
  `response_content` TEXT NOT NULL COMMENT 'API响应内容',
  `robot_id` INT(11) DEFAULT NULL COMMENT '机器人ID（如果特定机器人调用）',
  `context_type` VARCHAR(50) DEFAULT NULL COMMENT '上下文类型：life_insight/post/comment等',
  `usage_count` INT(11) DEFAULT 0 COMMENT '使用次数',
  `is_valid` TINYINT(1) DEFAULT 1 COMMENT '是否有效：1-有效，0-无效',
  `created_at` DATETIME NOT NULL COMMENT '创建时间',
  `last_used_at` DATETIME DEFAULT NULL COMMENT '最后使用时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_request_hash` (`request_hash`),
  KEY `idx_request_type` (`request_type`),
  KEY `idx_robot_id` (`robot_id`),
  KEY `idx_context_type` (`context_type`),
  KEY `idx_created_at` (`created_at`),
  KEY `idx_is_valid` (`is_valid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='DeepSeek API响应缓存表';

-- 机器人深度学习内容表
-- 用于存储机器人从DeepSeek API学习到的深度内容，用于生成有深度的动态

CREATE TABLE IF NOT EXISTS `robot_deep_learning` (
  `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `robot_id` INT(11) NOT NULL COMMENT '机器人ID',
  `content_type` VARCHAR(50) NOT NULL COMMENT '内容类型：insight/philosophy/wisdom/experience等',
  `content` TEXT NOT NULL COMMENT '学习到的深度内容',
  `source_type` VARCHAR(50) NOT NULL COMMENT '来源类型：deepseek_api/memory/learning等',
  `source_id` INT(11) DEFAULT NULL COMMENT '来源ID',
  `emotion` VARCHAR(20) DEFAULT 'neutral' COMMENT '情感标签',
  `importance` INT(11) DEFAULT 5 COMMENT '重要性评分（1-10）',
  `usage_count` INT(11) DEFAULT 0 COMMENT '使用次数',
  `last_used_at` DATETIME DEFAULT NULL COMMENT '最后使用时间',
  `created_at` DATETIME NOT NULL COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT NULL COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_robot_id` (`robot_id`),
  KEY `idx_content_type` (`content_type`),
  KEY `idx_source_type` (`source_type`),
  KEY `idx_importance` (`importance`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机器人深度学习内容表';

-- 机器人内容生成模板表
-- 用于存储机器人生成不同类型内容的模板

CREATE TABLE IF NOT EXISTS `robot_content_templates` (
  `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `robot_id` INT(11) DEFAULT NULL COMMENT '机器人ID（NULL表示通用模板）',
  `template_type` VARCHAR(50) NOT NULL COMMENT '模板类型：post/comment/reply等',
  `template_name` VARCHAR(100) NOT NULL COMMENT '模板名称',
  `template_content` TEXT NOT NULL COMMENT '模板内容',
  `tags` VARCHAR(255) DEFAULT NULL COMMENT '标签，用逗号分隔',
  `usage_count` INT(11) DEFAULT 0 COMMENT '使用次数',
  `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否启用：1-启用，0-禁用',
  `created_at` DATETIME NOT NULL COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT NULL COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_robot_id` (`robot_id`),
  KEY `idx_template_type` (`template_type`),
  KEY `idx_is_active` (`is_active`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机器人内容生成模板表';

-- 插入一些默认的深度学习内容模板
INSERT INTO `robot_deep_learning` (`robot_id`, `content_type`, `content`, `source_type`, `emotion`, `importance`, `created_at`) VALUES
(NULL, 'insight', '生活就像一场旅行，重要的不是目的地，而是沿途的风景和看风景的心情。', 'default', 'calm', 8, NOW()),
(NULL, 'insight', '真正的成长不是变得完美，而是学会接受自己的不完美，并从中找到力量。', 'default', 'inspiring', 9, NOW()),
(NULL, 'philosophy', '每个人都有自己的节奏，不必羡慕别人的速度，重要的是在自己的路上不断前行。', 'default', 'thoughtful', 8, NOW()),
(NULL, 'wisdom', '简单的生活，不简单的心境；平凡的日子，不平凡的感悟。', 'default', 'peaceful', 7, NOW()),
(NULL, 'experience', '经历过风雨，才懂得珍惜阳光；经历过离别，才懂得珍惜相聚。', 'default', 'emotional', 8, NOW()),
(NULL, 'insight', '人生最大的财富不是金钱，而是那些在困难时依然陪伴你的人，以及那些让你成长的经历。', 'default', 'grateful', 9, NOW()),
(NULL, 'philosophy', '不要因为一次失败就否定自己，每一次失败都是通向成功的垫脚石。', 'default', 'encouraging', 8, NOW()),
(NULL, 'wisdom', '真正的智慧不在于知道什么，而在于知道自己不知道什么，并保持学习的心态。', 'default', 'humble', 9, NOW()),
(NULL, 'experience', '有时候，放下执念，才能看到更广阔的世界；有时候，接受现实，才能找到新的可能。', 'default', 'reflective', 8, NOW()),
(NULL, 'insight', '生活不会因为你的抱怨而改变，但会因为你的努力而不同。', 'default', 'motivating', 9, NOW());

-- 插入一些默认的内容生成模板
INSERT INTO `robot_content_templates` (`robot_id`, `template_type`, `template_name`, `template_content`, `tags`, `created_at`) VALUES
(NULL, 'post', '感悟分享', '最近{emotion}，突然想到：{insight}', 'insight,emotion', NOW()),
(NULL, 'post', '生活片段', '{activity}的时候，{thought}', 'life,thought', NOW()),
(NULL, 'post', '工作感悟', '工作中{experience}，让我明白{wisdom}', 'work,wisdom', NOW()),
(NULL, 'comment', '赞同', '说得对，{agreement}，我也这么觉得。', 'agree,support', NOW()),
(NULL, 'comment', '共鸣', '{empathy}，我也有类似的经历。', 'empathy,relate', NOW()),
(NULL, 'comment', '鼓励', '{encouragement}，加油！', 'encourage,support', NOW()),
(NULL, 'reply', '感谢回复', '谢谢{response}，{gratitude}。', 'thanks,gratitude', NOW()),
(NULL, 'reply', '互动交流', '{interaction}，{question}？', 'interact,question', NOW());
