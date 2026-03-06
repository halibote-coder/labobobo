CREATE TABLE IF NOT EXISTS `robot_users_config` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `robot_id` INT NOT NULL COMMENT '机器人用户ID（关联users表）',
    `robot_name` VARCHAR(100) NOT NULL COMMENT '机器人名称',
    `personality` VARCHAR(50) DEFAULT 'friendly' COMMENT '性格类型',
    `profession` VARCHAR(50) DEFAULT 'general' COMMENT '职业类型',
    `speaking_style` VARCHAR(50) DEFAULT 'casual' COMMENT '说话风格',
    `emotional_state` VARCHAR(50) DEFAULT 'neutral' COMMENT '当前情绪状态',
    `personality_traits` TEXT COMMENT '人格特质（JSON格式）',
    `interests` TEXT COMMENT '兴趣爱好（JSON格式）',
    `activity_level` ENUM('low', 'medium', 'high') DEFAULT 'medium' COMMENT '活跃度',
    `daily_post_limit` INT DEFAULT 5 COMMENT '每日发动态限制',
    `daily_like_limit` INT DEFAULT 20 COMMENT '每日点赞限制',
    `daily_comment_limit` INT DEFAULT 10 COMMENT '每日评论限制',
    `daily_follow_limit` INT DEFAULT 15 COMMENT '每日关注限制',
    `last_post_time` TIMESTAMP NULL COMMENT '最后发动态时间',
    `last_like_time` TIMESTAMP NULL COMMENT '最后点赞时间',
    `last_comment_time` TIMESTAMP NULL COMMENT '最后评论时间',
    `last_follow_time` TIMESTAMP NULL COMMENT '最后关注时间',
    `last_friend_action_time` TIMESTAMP NULL COMMENT '最后好友操作时间',
    `status` ENUM('active', 'inactive') DEFAULT 'active' COMMENT '状态',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT '0000-00-00 00:00:00' ON UPDATE CURRENT_TIMESTAMP,
    INDEX `idx_robot_id` (`robot_id`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机器人用户配置表';


CREATE TABLE IF NOT EXISTS `robot_activity_log` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `robot_id` INT NOT NULL COMMENT '机器人ID',
    `activity_type` ENUM('post', 'like', 'comment', 'add_friend', 'accept_friend', 'follow') NOT NULL COMMENT '活动类型',
    `target_id` INT COMMENT '目标ID（动态ID、用户ID等）',
    `content` TEXT COMMENT '活动内容（动态内容、评论内容等）',
    `status` ENUM('success', 'failed') DEFAULT 'success' COMMENT '执行状态',
    `error_message` TEXT COMMENT '错误信息',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_robot_id` (`robot_id`),
    INDEX `idx_activity_type` (`activity_type`),
    INDEX `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机器人活动记录表';


CREATE TABLE IF NOT EXISTS `robot_daily_stats` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `robot_id` INT NOT NULL COMMENT '机器人ID',
    `stat_date` DATE NOT NULL COMMENT '统计日期',
    `posts_count` INT DEFAULT 0 COMMENT '发动态数量',
    `likes_count` INT DEFAULT 0 COMMENT '点赞数量',
    `comments_count` INT DEFAULT 0 COMMENT '评论数量',
    `follows_count` INT DEFAULT 0 COMMENT '关注数量',
    `friends_added` INT DEFAULT 0 COMMENT '添加好友数量',
    `friends_accepted` INT DEFAULT 0 COMMENT '接受好友数量',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT '0000-00-00 00:00:00' ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY `uk_robot_date` (`robot_id`, `stat_date`),
    INDEX `idx_stat_date` (`stat_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机器人每日统计表';
