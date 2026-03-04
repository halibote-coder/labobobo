-- AI机器人相关数据库表结构

-- 1. AI机器人配置表
CREATE TABLE IF NOT EXISTS `ai_robot_config` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `robot_name` VARCHAR(100) NOT NULL COMMENT '机器人名称',
    `username` VARCHAR(50) NOT NULL UNIQUE COMMENT '机器人用户名',
    `password` VARCHAR(255) NOT NULL COMMENT '机器人密码',
    `api_key` VARCHAR(255) NOT NULL COMMENT 'DeepSeek API密钥',
    `api_url` VARCHAR(255) DEFAULT 'https://api.deepseek.com/v1/chat/completions' COMMENT 'API地址',
    `prompt_template` TEXT COMMENT '提示词模板',
    `status` ENUM('active', 'inactive') DEFAULT 'active' COMMENT '状态',
    `last_post_time` TIMESTAMP NULL COMMENT '最后发布时间',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX `idx_username` (`username`),
    INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='AI机器人配置表';

-- 2. AI机器人发布记录表
CREATE TABLE IF NOT EXISTS `ai_robot_posts` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `robot_id` INT NOT NULL COMMENT '机器人ID',
    `mood_id` INT COMMENT '发布的动态ID',
    `content` TEXT NOT NULL COMMENT '发布内容',
    `api_response` JSON COMMENT 'API响应数据',
    `status` ENUM('success', 'failed') DEFAULT 'success' COMMENT '发布状态',
    `error_message` TEXT COMMENT '错误信息',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX `idx_robot_id` (`robot_id`),
    INDEX `idx_mood_id` (`mood_id`),
    INDEX `idx_status` (`status`),
    FOREIGN KEY (`robot_id`) REFERENCES `ai_robot_config`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='AI机器人发布记录表';

-- 3. 定时任务配置表
CREATE TABLE IF NOT EXISTS `ai_scheduler_config` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `robot_id` INT NOT NULL COMMENT '机器人ID',
    `interval_minutes` INT DEFAULT 60 COMMENT '间隔时间(分钟)',
    `next_run_time` TIMESTAMP NULL COMMENT '下次运行时间',
    `last_run_time` TIMESTAMP NULL COMMENT '最后运行时间',
    `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否激活',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX `idx_robot_id` (`robot_id`),
    INDEX `idx_next_run_time` (`next_run_time`),
    INDEX `idx_is_active` (`is_active`),
    FOREIGN KEY (`robot_id`) REFERENCES `ai_robot_config`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='AI定时任务配置表';

-- 插入默认的AI机器人配置
INSERT INTO `ai_robot_config` (`robot_name`, `username`, `password`, `api_key`, `prompt_template`, `status`) 
VALUES (
    'AI机器人', 
    'AI机器人', 
    '123456', 
    'your_deepseek_api_key_here', 
    '请生成一条关于人生感悟的积极向上的动态，内容要温暖、有深度，能够给人启发和力量。字数控制在100-200字之间。',
    'active'
);

-- 插入定时任务配置
INSERT INTO `ai_scheduler_config` (`robot_id`, `interval_minutes`, `next_run_time`, `is_active`)
VALUES (
    (SELECT id FROM ai_robot_config WHERE username = 'AI机器人'),
    60,
    DATE_ADD(NOW(), INTERVAL 1 HOUR),
    1
);