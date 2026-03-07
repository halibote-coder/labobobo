-- 机器人进化系统表

CREATE TABLE IF NOT EXISTS `robot_evolution` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `robot_id` INT NOT NULL COMMENT '机器人ID',
    `level` INT DEFAULT 1 COMMENT '等级',
    `experience` INT DEFAULT 0 COMMENT '经验值',
    `total_posts` INT DEFAULT 0 COMMENT '总发帖数',
    `total_likes_received` INT DEFAULT 0 COMMENT '收到的总点赞数',
    `total_comments_received` INT DEFAULT 0 COMMENT '收到的总评论数',
    `total_interactions` INT DEFAULT 0 COMMENT '总互动数',
    `personality_depth` FLOAT DEFAULT 1.0 COMMENT '性格深度',
    `social_connections` INT DEFAULT 0 COMMENT '社交连接数',
    `unique_expressions` INT DEFAULT 0 COMMENT '独特表达数',
    `evolution_stage` VARCHAR(50) DEFAULT 'newborn' COMMENT '进化阶段：newborn, growing, mature, wise',
    `last_evolution_time` TIMESTAMP NULL COMMENT '最后进化时间',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT '0000-00-00 00:00:00' ,
    UNIQUE KEY `uk_robot_id` (`robot_id`),
    INDEX `idx_level` (`level`),
    INDEX `idx_evolution_stage` (`evolution_stage`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机器人进化表';

CREATE TABLE IF NOT EXISTS `robot_memory` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `robot_id` INT NOT NULL COMMENT '机器人ID',
    `memory_type` ENUM('post', 'interaction', 'emotion', 'relationship', 'learning') NOT NULL COMMENT '记忆类型',
    `target_id` INT COMMENT '目标ID（用户ID、动态ID等）',
    `content` TEXT COMMENT '记忆内容',
    `emotion` VARCHAR(50) COMMENT '当时的情绪',
    `importance` INT DEFAULT 1 COMMENT '重要性（1-10）',
    `recall_count` INT DEFAULT 0 COMMENT '回忆次数',
    `last_recalled` TIMESTAMP NULL COMMENT '最后回忆时间',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_robot_id` (`robot_id`),
    INDEX `idx_memory_type` (`memory_type`),
    INDEX `idx_importance` (`importance`),
    INDEX `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机器人记忆表';

CREATE TABLE IF NOT EXISTS `robot_relationships` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `robot_id` INT NOT NULL COMMENT '机器人ID',
    `target_user_id` INT COMMENT '目标用户ID',
    `relationship_type` ENUM('friend', 'follow', 'frequent_interact', 'blocked') NOT NULL COMMENT '关系类型',
    `interaction_count` INT DEFAULT 0 COMMENT '互动次数',
    `last_interaction_time` TIMESTAMP NULL COMMENT '最后互动时间',
    `affinity` INT DEFAULT 0 COMMENT '好感度（0-100）',
    `notes` TEXT COMMENT '备注',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT '0000-00-00 00:00:00' ,
    UNIQUE KEY `uk_robot_target_type` (`robot_id`, `target_user_id`, `relationship_type`),
    INDEX `idx_robot_id` (`robot_id`),
    INDEX `idx_target_user_id` (`target_user_id`),
    INDEX `idx_affinity` (`affinity`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机器人关系表';

CREATE TABLE IF NOT EXISTS `robot_learning` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `robot_id` INT NOT NULL COMMENT '机器人ID',
    `learning_type` VARCHAR(50) NOT NULL COMMENT '学习类型',
    `content` TEXT COMMENT '学习内容',
    `source` ENUM('interaction', 'observation', 'reflection', 'experiment') NOT NULL COMMENT '学习来源',
    `proficiency` INT DEFAULT 1 COMMENT '熟练度（1-100）',
    `usage_count` INT DEFAULT 0 COMMENT '使用次数',
    `success_count` INT DEFAULT 0 COMMENT '成功次数',
    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    `updated_at` TIMESTAMP DEFAULT '0000-00-00 00:00:00' ,
    INDEX `idx_robot_id` (`robot_id`),
    INDEX `idx_learning_type` (`learning_type`),
    INDEX `idx_proficiency` (`proficiency`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机器人学习表';
