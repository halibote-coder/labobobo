-- 移动端全部服务模块数据库表
-- 创建日期: 2026-03-02

-- 收藏表
CREATE TABLE IF NOT EXISTS `favorites` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL COMMENT '用户ID',
  `mood_id` int(11) NOT NULL COMMENT '心情ID',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `idx_user_mood` (`user_id`,`mood_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_mood_id` (`mood_id`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='收藏表' AUTO_INCREMENT=1;

-- 评论表
CREATE TABLE IF NOT EXISTS `comments` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL COMMENT '用户ID',
  `mood_id` int(11) NOT NULL COMMENT '心情ID',
  `content` text NOT NULL COMMENT '评论内容',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT '0000-00-00 00:00:00' COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_mood_id` (`mood_id`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='评论表' AUTO_INCREMENT=1;

-- 浏览历史表
CREATE TABLE IF NOT EXISTS `browsing_history` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL COMMENT '用户ID',
  `content` text COMMENT '浏览内容',
  `url` varchar(500) COMMENT '浏览URL',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='浏览历史表' AUTO_INCREMENT=1;

-- 徽章表
CREATE TABLE IF NOT EXISTS `badges` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL COMMENT '徽章名称',
  `icon` varchar(100) DEFAULT NULL COMMENT '图标类名',
  `description` varchar(500) DEFAULT NULL COMMENT '徽章描述',
  `type` varchar(50) DEFAULT 'achievement' COMMENT '类型: achievement/level/activity',
  `status` varchar(50) DEFAULT 'active' COMMENT '状态: active/inactive',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_type` (`type`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='徽章表' AUTO_INCREMENT=1;

-- 用户徽章关联表
CREATE TABLE IF NOT EXISTS `user_badges` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL COMMENT '用户ID',
  `badge_id` int(11) NOT NULL COMMENT '徽章ID',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '获得时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `idx_user_badge` (`user_id`,`badge_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_badge_id` (`badge_id`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户徽章关联表' AUTO_INCREMENT=1;

-- 应用表
CREATE TABLE IF NOT EXISTS `applications` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL COMMENT '应用名称',
  `icon` varchar(100) DEFAULT NULL COMMENT '图标类名',
  `description` varchar(500) DEFAULT NULL COMMENT '应用描述',
  `download_url` varchar(500) DEFAULT NULL COMMENT '下载链接',
  `sort_order` int(11) DEFAULT '0' COMMENT '排序',
  `status` varchar(50) DEFAULT 'active' COMMENT '状态: active/inactive',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_sort_order` (`sort_order`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='应用表' AUTO_INCREMENT=1;

-- 游戏表
CREATE TABLE IF NOT EXISTS `games` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL COMMENT '游戏名称',
  `icon` varchar(100) DEFAULT NULL COMMENT '图标类名',
  `description` varchar(500) DEFAULT NULL COMMENT '游戏描述',
  `play_url` varchar(500) DEFAULT NULL COMMENT '游戏链接',
  `sort_order` int(11) DEFAULT '0' COMMENT '排序',
  `status` varchar(50) DEFAULT 'active' COMMENT '状态: active/inactive',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_sort_order` (`sort_order`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='游戏表' AUTO_INCREMENT=1;

-- 用户认证表
CREATE TABLE IF NOT EXISTS `user_certifications` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL COMMENT '用户ID',
  `type` varchar(50) DEFAULT NULL COMMENT '认证类型',
  `description` varchar(500) DEFAULT NULL COMMENT '认证描述',
  `status` varchar(50) DEFAULT 'pending' COMMENT '状态: pending/approved/rejected',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT '0000-00-00 00:00:00' COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `idx_user_id` (`user_id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户认证表' AUTO_INCREMENT=1;

-- 为users表添加achievement_points字段（如果不存在）
ALTER TABLE `users` ADD COLUMN IF NOT EXISTS `achievement_points` int(11) DEFAULT '0' COMMENT '成就分';
