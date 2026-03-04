-- phpMyAdmin SQL Dump
-- version phpStudy 2014
-- http://www.phpmyadmin.net
--
-- 主机: localhost
-- 生成日期: 2026 �?02 �?25 �?08:57
-- 服务器版本: 5.5.53
-- PHP 版本: 5.6.27

SET SQL_MODE="NO_AUTO_VALUE_ON_ZERO";
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;

--
-- 数据库: `task_management`
--

-- --------------------------------------------------------

--
-- 表的结构 `advertisement`
--

CREATE TABLE IF NOT EXISTS `advertisement` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL COMMENT '广告标题',
  `image_url` varchar(500) NOT NULL COMMENT '广告图片URL',
  `link_url` varchar(500) DEFAULT NULL COMMENT '广告链接URL',
  `ad_type` varchar(50) DEFAULT 'banner' COMMENT '广告类型: splash/banner/interstitial',
  `position_code` varchar(50) DEFAULT NULL COMMENT '广告位代码',
  `status` varchar(50) DEFAULT 'active' COMMENT '状态: active/inactive',
  `start_time` datetime DEFAULT NULL COMMENT '开始时间',
  `end_time` datetime DEFAULT NULL COMMENT '结束时间',
  `priority` int(11) DEFAULT '0' COMMENT '优先级，数字越大优先级越高',
  `click_count` int(11) DEFAULT '0' COMMENT '点击次数',
  `view_count` int(11) DEFAULT '0' COMMENT '展示次数',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT '0000-00-00 00:00:00',
  PRIMARY KEY (`id`),
  KEY `idx_status` (`status`),
  KEY `idx_ad_type` (`ad_type`),
  KEY `idx_position_code` (`position_code`),
  KEY `idx_start_end_time` (`start_time`,`end_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='广告表' AUTO_INCREMENT=1 ;

-- --------------------------------------------------------

--
-- 表的结构 `ad_position`
--

CREATE TABLE IF NOT EXISTS `ad_position` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL COMMENT '广告位名称',
  `code` varchar(50) NOT NULL COMMENT '广告位代码',
  `description` varchar(255) DEFAULT NULL COMMENT '描述',
  `width` int(11) DEFAULT NULL COMMENT '宽度(px)',
  `height` int(11) DEFAULT NULL COMMENT '高度(px)',
  `platform` varchar(20) DEFAULT 'mobile' COMMENT '平台: mobile/desktop/both',
  `status` varchar(50) DEFAULT 'active' COMMENT '状态: active/inactive',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`),
  KEY `idx_code` (`code`),
  KEY `idx_platform` (`platform`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 COMMENT='广告位表' AUTO_INCREMENT=6 ;

--
-- 转存表中的数据 `ad_position`
--

INSERT INTO `ad_position` (`id`, `name`, `code`, `description`, `width`, `height`, `platform`, `status`, `created_at`) VALUES
(1, '开屏广告', 'splash_screen', 'APP启动时的开屏广告', 375, 667, 'mobile', 'active', '2026-02-25 03:10:46'),
(2, '首页横幅', 'home_banner', '首页顶部横幅广告', 375, 100, 'mobile', 'active', '2026-02-25 03:10:46'),
(3, '任务列表插屏', 'task_list_interstitial', '任务列表页插屏广告', 375, 400, 'mobile', 'active', '2026-02-25 03:10:46'),
(4, '心情列表插屏', 'mood_list_interstitial', '心情列表页插屏广告', 375, 400, 'mobile', 'active', '2026-02-25 03:10:46'),
(5, '消息列表插屏', 'message_list_interstitial', '消息列表页插屏广告', 375, 400, 'mobile', 'active', '2026-02-25 03:10:46');

-- --------------------------------------------------------

--
-- 表的结构 `ad_statistics`
--

CREATE TABLE IF NOT EXISTS `ad_statistics` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `ad_id` int(11) NOT NULL COMMENT '广告ID',
  `user_id` int(11) DEFAULT NULL COMMENT '用户ID',
  `action` varchar(20) NOT NULL COMMENT '操作类型: view/click',
  `ip_address` varchar(50) DEFAULT NULL COMMENT 'IP地址',
  `user_agent` varchar(500) DEFAULT NULL COMMENT '用户代理',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_ad_id` (`ad_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_action` (`action`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='广告统计表' AUTO_INCREMENT=1 ;

-- --------------------------------------------------------

--
-- 表的结构 `comment_likes`
--

CREATE TABLE IF NOT EXISTS `comment_likes` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `comment_id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `idx_comment_user` (`comment_id`,`user_id`),
  KEY `idx_comment_id` (`comment_id`),
  KEY `idx_user_id` (`user_id`)
) ENGINE=MyISAM  DEFAULT CHARSET=utf8 AUTO_INCREMENT=3 ;

--
-- 转存表中的数据 `comment_likes`
--

INSERT INTO `comment_likes` (`id`, `comment_id`, `user_id`, `created_at`) VALUES
(1, 9, 5, '2026-02-07 05:59:52');

-- --------------------------------------------------------

--
-- 表的结构 `feedback`
--

CREATE TABLE IF NOT EXISTS `feedback` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL,
  `content` text COLLATE utf8mb4_unicode_ci NOT NULL,
  `type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `status` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT 'pending',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci AUTO_INCREMENT=5 ;

--
-- 转存表中的数据 `feedback`
--

INSERT INTO `feedback` (`id`, `user_id`, `content`, `type`, `status`, `created_at`, `updated_at`) VALUES
(1, 5, '好好好', 'suggestion', 'pending', '2026-02-04 03:28:13', '0000-00-00 00:00:00'),
(2, 5, '3424242424', 'bug', 'pending', '2026-02-04 03:28:46', '0000-00-00 00:00:00'),
(3, 5, '341231313', 'question', 'pending', '2026-02-04 03:32:00', '0000-00-00 00:00:00'),
(4, 5, '惆怅长岑长', 'other', 'pending', '2026-02-04 03:32:11', '0000-00-00 00:00:00');

-- --------------------------------------------------------

--
-- 表的结构 `friend_groups`
--

CREATE TABLE IF NOT EXISTS `friend_groups` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `name` varchar(50) NOT NULL,
  `description` text,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` date NOT NULL DEFAULT '0000-00-00',
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_group` (`user_id`,`name`),
  KEY `idx_user_id` (`user_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8 AUTO_INCREMENT=1 ;

-- --------------------------------------------------------

--
-- 表的结构 `messages`
--

CREATE TABLE IF NOT EXISTS `messages` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `sender_id` int(11) NOT NULL COMMENT '发送者用户ID',
  `receiver_id` int(11) NOT NULL COMMENT '接收者用户ID',
  `subject` varchar(255) NOT NULL COMMENT '消息主题',
  `content` text NOT NULL COMMENT '消息内容',
  `is_read` tinyint(1) DEFAULT '0' COMMENT '是否已读：0-未读，1-已读',
  `is_deleted_by_sender` tinyint(1) DEFAULT '0' COMMENT '发送者是否删除：0-未删除，1-已删除',
  `is_deleted_by_receiver` tinyint(1) DEFAULT '0' COMMENT '接收者是否删除：0-未删除，1-已删除',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `read_at` timestamp NULL DEFAULT NULL COMMENT '阅读时间',
  PRIMARY KEY (`id`),
  KEY `idx_sender_id` (`sender_id`),
  KEY `idx_receiver_id` (`receiver_id`),
  KEY `idx_is_read` (`is_read`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 COMMENT='站内信表' AUTO_INCREMENT=6 ;

--
-- 转存表中的数据 `messages`
--

INSERT INTO `messages` (`id`, `sender_id`, `receiver_id`, `subject`, `content`, `is_read`, `is_deleted_by_sender`, `is_deleted_by_receiver`, `created_at`, `read_at`) VALUES
(1, 5, 1, '1111111', '111111', 1, 0, 0, '2026-02-04 10:42:51', '2026-02-04 10:43:16'),
(2, 1, 5, '', '测试收到私信了么', 1, 0, 0, '2026-02-07 08:09:43', '2026-02-07 08:33:19'),
(3, 1, 5, '', '现在是16:35，我发你私信了喂！', 0, 0, 0, '2026-02-07 08:34:43', NULL),
(4, 5, 1, '提及通知', '@hali 在动态中提到了你', 1, 0, 0, '2026-02-07 09:51:47', '2026-02-07 09:52:47'),
(5, 5, 1, '关注通知', 'hali关注了你', 1, 0, 0, '2026-02-25 04:40:55', '2026-02-25 04:42:54');

-- --------------------------------------------------------

--
-- 表的结构 `mood`
--

CREATE TABLE IF NOT EXISTS `mood` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `content` text NOT NULL,
  `topics` text COMMENT '话题标签JSON数组',
  `mentions` text COMMENT '@提及用户ID数组',
  `images` text CHARACTER SET utf8,
  `location` varchar(255) CHARACTER SET utf8 DEFAULT NULL,
  `visibility` varchar(20) CHARACTER SET utf8 NOT NULL DEFAULT 'public' COMMENT '''public''（全部可见）、''friends''（好友可见）、''private''（仅自己可见）',
  `likes` int(11) DEFAULT '0',
  `comments` int(11) DEFAULT '0',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` date NOT NULL DEFAULT '0000-00-00',
  `views` int(11) DEFAULT '0' COMMENT '浏览次数',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=MyISAM  DEFAULT CHARSET=utf8mb4 AUTO_INCREMENT=75 ;

--
-- 转存表中的数据 `mood`
--

INSERT INTO `mood` (`id`, `user_id`, `content`, `topics`, `mentions`, `images`, `location`, `visibility`, `likes`, `comments`, `created_at`, `updated_at`, `views`) VALUES
(1, 5, '测试测试', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 06:11:21', '2026-02-02', 1),
(2, 5, '测试', NULL, NULL, '["/static/uploads/images/eeb33cb6f62e4401a2baad570d268da4.jpg"]', NULL, 'public', 0, 0, '2026-02-02 06:13:02', '2026-02-02', 1),
(3, 5, '测试多张', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 06:18:32', '2026-02-02', 1),
(4, 5, '测试多张', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 06:19:18', '2026-02-02', 1),
(5, 5, '测试多张', NULL, NULL, NULL, NULL, 'public', 1, 0, '2026-02-02 06:34:21', '2026-02-02', 1),
(6, 5, '测试测试', NULL, NULL, '["/static/uploads/images/df7cddff025b4fa7809f4e5577d1605b.jpg", "/static/uploads/images/a21a88ef686748718e00b21214738db5.jpg"]', NULL, 'public', 1, 2, '2026-02-02 06:52:12', '2026-02-02', 1),
(7, 5, '测试一张', NULL, NULL, '["/static/uploads/images/5b90c0ce4f4c4814b7df7d469a486459.jpg"]', NULL, 'public', 1, 0, '2026-02-02 07:05:55', '2026-02-02', 1),
(8, 5, '测试两张', NULL, NULL, '["/static/uploads/images/1295fbbb304a4c9e98974c7572f58074.jpg", "/static/uploads/images/d63179477a40412f8a5712dc7eff3ba7.jpg"]', NULL, 'public', 2, 0, '2026-02-02 07:06:16', '2026-02-02', 0),
(9, 2, '我是另外一个人', NULL, NULL, NULL, NULL, 'public', 2, 0, '2026-02-02 07:13:01', '2026-02-02', 3),
(10, 5, '测试加载', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 07:41:18', '2026-02-02', 0),
(11, 5, '测试超过10条加载', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 07:41:31', '2026-02-02', 0),
(12, 5, '测试超过10条加载', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 07:41:33', '2026-02-02', 0),
(13, 5, '测试超过10条加载', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 07:41:35', '2026-02-02', 0),
(14, 5, '测试超过10条加载', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 07:41:37', '2026-02-02', 0),
(15, 5, '测试超过10条加载1111', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 07:41:41', '2026-02-02', 1),
(16, 5, '测试超过10条加载·112344', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 07:41:46', '2026-02-02', 1),
(17, 5, '恶趣味群二群二群二群', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 07:41:57', '2026-02-02', 1),
(18, 5, '耳温枪额群翁群翁', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 07:42:00', '2026-02-02', 1),
(19, 5, '测试超过10条加载2313131', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 07:43:03', '2026-02-02', 1),
(20, 5, '测试超过10条加载323232', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 07:43:07', '2026-02-02', 1),
(21, 2, '我的朋友圈呢？', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 08:31:46', '2026-02-02', 3),
(22, 5, '2222', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-02 09:25:24', '2026-02-02', 1),
(23, 5, '222222', NULL, NULL, NULL, NULL, 'public', 1, 0, '2026-02-02 09:25:37', '2026-02-02', 1),
(24, 5, '2222', NULL, NULL, NULL, NULL, 'public', 1, 0, '2026-02-02 09:25:48', '2026-02-02', 1),
(25, 2, '我的halibote ，这是我的第一条朋友圈', NULL, NULL, NULL, NULL, 'public', 2, 0, '2026-02-03 04:16:34', '2026-02-03', 3),
(26, 1, '我是李波，我的id是1，这是我的第一条朋友圈', NULL, NULL, NULL, NULL, 'public', 2, 0, '2026-02-03 04:17:29', '2026-02-03', 3),
(27, 5, '测试地址能不能显示', NULL, NULL, NULL, '北京市海淀区', 'public', 1, 2, '2026-02-03 05:49:07', '2026-02-03', 1),
(28, 5, '2026年2月3日，借助AI，凭一己之类，完成了朋友圈的模块功能！AI真的能加速程序员的失业速度！除了特别复杂的逻辑之外，简单的逻辑基本都可以实现了！', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-03 06:07:55', '2026-02-03', 1),
(29, 5, '有了AI，之前遥不可及的功能真的可以在极短的时间内实现！现在生成的代码可能还需要调试，可能在不久的将来，自动编程自动测试自动发布！', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-03 06:15:30', '2026-02-03', 1),
(30, 5, '测试弹框！', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-03 06:17:08', '2026-02-03', 1),
(31, 5, '测试弹框提醒！', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-03 06:18:15', '2026-02-03', 1),
(32, 5, '冲冲冲', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-03 06:19:32', '2026-02-03', 1),
(33, 5, '燕云十六声', NULL, NULL, '["/static/uploads/images/17fb2a892ec740cb814c9d8cc8153e69.jpeg"]', NULL, 'public', 0, 0, '2026-02-03 06:28:52', '2026-02-03', 1),
(34, 5, '测试3张图片', NULL, NULL, '["/static/uploads/images/c5856dbc8e8540f881beadea771bac14.jpg"]', NULL, 'public', 1, 1, '2026-02-03 07:06:37', '2026-02-03', 1),
(36, 5, '三张照片！', NULL, NULL, '["/static/uploads/images/03b56aa4fa9841d5b3b622d97e5e3436.jpeg", "/static/uploads/images/d324648f6966412fb216997fe6fcead3.jpg", "/static/uploads/images/cf457087323649dab0e18461cdc8e1d2.jpg"]', NULL, 'public', 0, 0, '2026-02-03 07:12:26', '2026-02-03', 1),
(37, 5, '测试9张', NULL, NULL, '["/static/uploads/images/5c3f79c238ec4b00aef2b06a7320ba20.jpg", "/static/uploads/images/368c50c06bd5491f819005185aaf51ad.jpg", "/static/uploads/images/a2402a59fcfd4061bebf3e41a00fbd23.jpg", "/static/uploads/images/c1401a62e4684a20a39ce5f1191c81de.jpg", "/static/uploads/images/e7487a1ac08f438e998be46863aa5a62.jpg", "/static/uploads/images/0ccfc800c4ac41549fe17c3967d48caf.jpg", "/static/uploads/images/243d1ce4e6cb4169adf4147ce71e03f8.jpg", "/static/uploads/images/4e5adfc79d0a4235b51d73748c1baa34.jpg", "/static/uploads/images/e0f75b423a3741d0895a6252dbab0dcc.jpg"]', NULL, 'public', 0, 0, '2026-02-03 07:13:09', '2026-02-03', 1),
(39, 5, '这一条动态，我只想让好友看到，其他人看不到！！！', NULL, NULL, NULL, NULL, 'friends', 0, 0, '2026-02-03 09:19:19', '2026-02-03', 1),
(40, 5, '这一条动态，自己能看到，其他人看不到！', NULL, NULL, NULL, NULL, 'private', 0, 0, '2026-02-03 09:19:47', '2026-02-03', 1),
(41, 6, '2026，马上发财！', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-03 09:34:34', '2026-02-03', 1),
(42, 5, '?', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-03 09:36:30', '2026-02-03', 1),
(43, 5, '?', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-03 09:37:21', '2026-02-03', 1),
(44, 5, '?', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-03 09:47:48', '2026-02-03', 2),
(45, 5, '?', NULL, NULL, NULL, NULL, 'public', 1, 0, '2026-02-03 09:48:49', '2026-02-03', 2),
(46, 5, '发心情，得成就分！', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-04 06:57:52', '2026-02-04', 2),
(47, 5, '发心情，得成就分！', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-04 07:35:17', '2026-02-04', 3),
(58, 1, '新人报道，请多多指教！！！', NULL, NULL, NULL, NULL, 'public', 1, 0, '2026-02-04 08:55:25', '2026-02-04', 3),
(56, 5, '为什么成就分不对！！！', NULL, NULL, NULL, NULL, 'undefined', 0, 0, '2026-02-04 08:38:14', '2026-02-04', 1),
(59, 5, '### 高优先级缺失功能（立即解决）\r\n1. 动态分享和互动系统 - 核心社交功能完全缺失\r\n   \r\n   - 好友动态聚合展示\r\n   - 点赞、评论、分享功能\r\n   - @提及好友功能\r\n   - 私信聊天系统\r\n2. 好友推荐机制 - 用户增长的关键工具\r\n   \r\n   - 智能好友推荐算法\r\n   - 共同好友发现\r\n   - 兴趣标签匹配\r\n### 中优先级缺失功能（短期完善）\r\n3. 内容分发和推荐\r\n   \r\n   - 个性化动态流算法\r\n   - 热门内容发现机制\r\n   - 推送通知服务\r\n4. 社交数据分析\r\n   \r\n   - 用户活跃度监控\r\n   - 互动行为分析\r\n   - 社交网络密度统计\r\n## ? 实施路线图\r\n### 第一阶段（1-2周）：核心社交功能\r\n- 实现动态发布和展示系统\r\n- 添加点赞评论互动功能\r\n- 构建基础的好友推荐算法\r\n### 第二阶段（2-3周）：内容分发优化\r\n- 开发个性化推荐系统\r\n- 实现推送通知机制\r\n- 完善内容分类管理\r\n### 第三阶段（3-4周）：运营工具建设\r\n- 构建数据分析仪表板\r\n- 开发活动管理系统\r\n- 优化用户增长策略\r\n## ? 预期运营效果\r\n用户增长指', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-04 09:00:20', '2026-02-04', 3),
(60, 5, '今天心情不错，功能是越来越强大了！?，可以发表情，又可以发图片！', NULL, NULL, NULL, NULL, 'public', 2, 1, '2026-02-05 03:27:40', '2026-02-05', 3),
(61, 1, '发现一个新大陆！！！', NULL, NULL, NULL, NULL, 'public', 2, 1, '2026-02-05 03:28:37', '2026-02-05', 3),
(62, 1, '我不想玩微信了，玩这个，反正大家不知道我是谁！', NULL, NULL, NULL, NULL, 'undefined', 1, 0, '2026-02-05 03:29:17', '2026-02-05', 1),
(64, 5, '今天用AI 增加了手机端朋友圈的逻辑', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-06 05:44:48', '2026-02-06', 3),
(65, 5, '测试下手机版发布心情', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-06 05:47:45', '2026-02-06', 3),
(66, 5, 'AI自动编码 被我折磨得宕机了，开始胡言乱语了！', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-06 06:38:03', '2026-02-06', 3),
(67, 5, '还是要按照思路来要求AI，要不然AI他自己很很乱，提示语言尽量明确\r\n比如你想要一套手机端代码，\r\n你得规划好哪些模块，哪些页面，命名规则，跳转链接等。整体框架有了，然后再逐步修复BUG和用户体验', NULL, NULL, NULL, NULL, 'undefined', 0, 0, '2026-02-06 06:40:16', '2026-02-06', 1),
(68, 5, '测试手机端动态', NULL, NULL, NULL, NULL, 'public', 1, 1, '2026-02-07 04:13:45', '2026-02-07', 3),
(69, 1, '哟，几天不见，完善了这么多功能了呀！', NULL, NULL, NULL, NULL, 'public', 2, 1, '2026-02-07 05:40:07', '2026-02-07', 3),
(70, 5, '试一试 #创建话题 哈哈哈 @libo', NULL, NULL, NULL, NULL, 'public', 1, 0, '2026-02-07 09:51:47', '2026-02-07', 3),
(71, 5, '今天增加了开屏广告和广告位管理功能', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-25 03:30:55', '2026-02-25', 3),
(72, 5, '修正了关注数的逻辑', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-25 03:31:16', '2026-02-25', 3),
(73, 1, '我来了，发现关注没有发私信给我呀', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-25 04:10:04', '2026-02-25', 3),
(74, 2, '我是哈利波特，新用户', NULL, NULL, NULL, NULL, 'public', 0, 0, '2026-02-25 04:11:24', '2026-02-25', 3);

-- --------------------------------------------------------

--
-- 表的结构 `mood_comments`
--

CREATE TABLE IF NOT EXISTS `mood_comments` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `mood_id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `content` text NOT NULL,
  `reply_to` int(11) DEFAULT NULL,
  `likes` int(11) NOT NULL DEFAULT '0',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_mood_id` (`mood_id`),
  KEY `idx_user_id` (`user_id`)
) ENGINE=MyISAM  DEFAULT CHARSET=utf8 AUTO_INCREMENT=10 ;

--
-- 转存表中的数据 `mood_comments`
--

INSERT INTO `mood_comments` (`id`, `mood_id`, `user_id`, `content`, `likes`, `created_at`) VALUES
(1, 6, 5, '完成没有问题了', 0, '2026-02-02 06:53:41'),
(2, 6, 5, '好好好', 0, '2026-02-02 06:53:52'),
(3, 27, 5, '测试1', 0, '2026-02-03 06:02:27'),
(4, 27, 5, '测试2', 0, '2026-02-03 06:02:33'),
(5, 34, 5, '23131', 0, '2026-02-03 07:07:14'),
(6, 61, 1, '@hali 你能看到吗？', 0, '2026-02-05 03:30:26'),
(7, 60, 1, '茫茫人海中相遇！', 0, '2026-02-05 03:30:44'),
(8, 68, 5, '评论', 0, '2026-02-07 05:36:40'),
(9, 69, 1, '测试下评论', 1, '2026-02-07 05:44:19');

-- --------------------------------------------------------

--
-- 表的结构 `mood_likes`
--

CREATE TABLE IF NOT EXISTS `mood_likes` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `mood_id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_like` (`mood_id`,`user_id`),
  KEY `idx_mood_id` (`mood_id`),
  KEY `idx_user_id` (`user_id`)
) ENGINE=MyISAM  DEFAULT CHARSET=utf8 AUTO_INCREMENT=42 ;

--
-- 转存表中的数据 `mood_likes`
--

INSERT INTO `mood_likes` (`id`, `mood_id`, `user_id`, `created_at`) VALUES
(2, 6, 5, '2026-02-02 06:53:20'),
(3, 8, 5, '2026-02-02 07:06:22'),
(4, 7, 5, '2026-02-02 07:06:24'),
(5, 5, 5, '2026-02-02 07:06:27'),
(6, 8, 2, '2026-02-02 07:12:48'),
(7, 9, 2, '2026-02-02 07:15:26'),
(8, 26, 5, '2026-02-03 04:17:55'),
(22, 25, 5, '2026-02-03 05:50:57'),
(10, 24, 5, '2026-02-03 04:17:58'),
(11, 23, 5, '2026-02-03 04:18:05'),
(14, 26, 1, '2026-02-03 04:19:03'),
(15, 25, 1, '2026-02-03 04:19:04'),
(21, 9, 5, '2026-02-03 05:50:18'),
(23, 27, 5, '2026-02-03 06:02:05'),
(26, 34, 5, '2026-02-03 07:07:18'),
(27, 45, 5, '2026-02-03 10:06:11'),
(29, 62, 1, '2026-02-05 03:29:45'),
(30, 61, 1, '2026-02-05 03:29:46'),
(31, 60, 1, '2026-02-05 03:30:32'),
(34, 61, 5, '2026-02-06 03:28:11'),
(33, 60, 5, '2026-02-06 03:05:31'),
(35, 69, 1, '2026-02-07 05:40:16'),
(36, 58, 1, '2026-02-07 05:40:18'),
(38, 69, 5, '2026-02-07 05:54:15'),
(41, 68, 5, '2026-02-07 10:33:13'),
(40, 70, 1, '2026-02-07 09:53:12');

-- --------------------------------------------------------

--
-- 表的结构 `mood_mentions`
--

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
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 COMMENT='动态@提及表' AUTO_INCREMENT=2 ;

--
-- 转存表中的数据 `mood_mentions`
--

INSERT INTO `mood_mentions` (`id`, `mood_id`, `mentioned_user_id`, `mentioning_user_id`, `is_notified`, `created_at`) VALUES
(1, 70, 1, 5, 0, '2026-02-07 09:51:47');

-- --------------------------------------------------------

--
-- 表的结构 `mood_topics`
--

CREATE TABLE IF NOT EXISTS `mood_topics` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `mood_id` int(11) NOT NULL COMMENT '动态ID',
  `topic` varchar(100) NOT NULL COMMENT '话题名称',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_mood_id` (`mood_id`),
  KEY `idx_topic` (`topic`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 COMMENT='动态话题标签表' AUTO_INCREMENT=2 ;

--
-- 转存表中的数据 `mood_topics`
--

INSERT INTO `mood_topics` (`id`, `mood_id`, `topic`, `created_at`) VALUES
(1, 70, '创建话题', '2026-02-07 09:51:47');

-- --------------------------------------------------------

--
-- 表的结构 `mood_views`
--

CREATE TABLE IF NOT EXISTS `mood_views` (
  `id` int(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `mood_id` int(11) NOT NULL COMMENT '动态ID',
  `user_id` int(11) NOT NULL COMMENT '用户ID',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '浏览时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_mood_user` (`mood_id`,`user_id`) COMMENT '唯一索引，防止重复浏览',
  KEY `idx_mood_id` (`mood_id`) COMMENT '动态ID索引',
  KEY `idx_user_id` (`user_id`) COMMENT '用户ID索引'
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 COMMENT='动态浏览记录表' AUTO_INCREMENT=3567 ;

--
-- 转存表中的数据 `mood_views`
--

INSERT INTO `mood_views` (`id`, `mood_id`, `user_id`, `created_at`) VALUES
(1, 67, 5, '2026-02-06 08:15:17'),
(2, 66, 5, '2026-02-06 08:15:17'),
(3, 65, 5, '2026-02-06 08:15:17'),
(4, 64, 5, '2026-02-06 08:15:17'),
(5, 61, 5, '2026-02-06 08:15:17'),
(6, 60, 5, '2026-02-06 08:15:17'),
(7, 59, 5, '2026-02-06 08:15:17'),
(8, 58, 5, '2026-02-06 08:15:17'),
(9, 56, 5, '2026-02-06 08:15:17'),
(10, 47, 5, '2026-02-06 08:15:17'),
(19, 46, 5, '2026-02-06 08:15:18'),
(20, 45, 5, '2026-02-06 08:15:18'),
(61, 44, 5, '2026-02-06 08:20:04'),
(62, 43, 5, '2026-02-06 08:20:04'),
(63, 42, 5, '2026-02-06 08:20:04'),
(64, 40, 5, '2026-02-06 08:20:04'),
(65, 39, 5, '2026-02-06 08:20:04'),
(66, 37, 5, '2026-02-06 08:20:04'),
(67, 36, 5, '2026-02-06 08:20:04'),
(68, 34, 5, '2026-02-06 08:20:04'),
(69, 33, 5, '2026-02-06 08:20:04'),
(70, 32, 5, '2026-02-06 08:20:04'),
(376, 41, 5, '2026-02-07 03:00:27'),
(384, 31, 5, '2026-02-07 03:00:30'),
(385, 30, 5, '2026-02-07 03:00:30'),
(386, 29, 5, '2026-02-07 03:00:30'),
(387, 28, 5, '2026-02-07 03:00:30'),
(388, 27, 5, '2026-02-07 03:00:30'),
(389, 26, 5, '2026-02-07 03:00:30'),
(390, 25, 5, '2026-02-07 03:00:30'),
(391, 24, 5, '2026-02-07 03:00:32'),
(392, 23, 5, '2026-02-07 03:00:32'),
(393, 22, 5, '2026-02-07 03:00:32'),
(394, 21, 5, '2026-02-07 03:00:32'),
(395, 20, 5, '2026-02-07 03:00:32'),
(396, 19, 5, '2026-02-07 03:00:32'),
(397, 18, 5, '2026-02-07 03:00:32'),
(398, 17, 5, '2026-02-07 03:00:32'),
(399, 16, 5, '2026-02-07 03:00:32'),
(400, 15, 5, '2026-02-07 03:00:32'),
(404, 7, 5, '2026-02-07 03:01:28'),
(406, 6, 5, '2026-02-07 03:01:28'),
(408, 5, 5, '2026-02-07 03:01:28'),
(410, 4, 5, '2026-02-07 03:01:28'),
(412, 3, 5, '2026-02-07 03:01:28'),
(414, 2, 5, '2026-02-07 03:01:29'),
(416, 1, 5, '2026-02-07 03:01:29'),
(990, 9, 5, '2026-02-07 03:39:51'),
(1077, 68, 5, '2026-02-07 04:13:45'),
(1306, 68, 1, '2026-02-07 05:39:09'),
(1307, 66, 1, '2026-02-07 05:39:10'),
(1308, 65, 1, '2026-02-07 05:39:10'),
(1309, 64, 1, '2026-02-07 05:39:10'),
(1310, 62, 1, '2026-02-07 05:39:10'),
(1311, 61, 1, '2026-02-07 05:39:10'),
(1312, 60, 1, '2026-02-07 05:39:10'),
(1313, 59, 1, '2026-02-07 05:39:10'),
(1314, 58, 1, '2026-02-07 05:39:10'),
(1315, 47, 1, '2026-02-07 05:39:10'),
(1329, 26, 1, '2026-02-07 05:39:20'),
(1368, 69, 1, '2026-02-07 05:40:14'),
(1448, 69, 5, '2026-02-07 05:45:02'),
(1504, 25, 1, '2026-02-07 05:56:41'),
(1505, 21, 1, '2026-02-07 05:56:41'),
(1506, 9, 1, '2026-02-07 05:56:41'),
(1959, 46, 1, '2026-02-07 08:09:26'),
(1960, 45, 1, '2026-02-07 08:09:26'),
(1961, 44, 1, '2026-02-07 08:09:26'),
(2517, 70, 5, '2026-02-07 09:51:54'),
(2565, 70, 1, '2026-02-07 09:52:39'),
(2606, 72, 5, '2026-02-25 03:31:38'),
(2607, 71, 5, '2026-02-25 03:31:38'),
(2626, 72, 2, '2026-02-25 03:35:05'),
(2627, 71, 2, '2026-02-25 03:35:06'),
(2628, 70, 2, '2026-02-25 03:35:06'),
(2629, 69, 2, '2026-02-25 03:35:07'),
(2630, 68, 2, '2026-02-25 03:35:07'),
(2631, 66, 2, '2026-02-25 03:35:07'),
(2632, 65, 2, '2026-02-25 03:35:07'),
(2633, 64, 2, '2026-02-25 03:35:07'),
(2634, 61, 2, '2026-02-25 03:35:07'),
(2635, 60, 2, '2026-02-25 03:35:07'),
(2654, 59, 2, '2026-02-25 03:35:16'),
(2655, 47, 2, '2026-02-25 03:35:16'),
(2688, 58, 2, '2026-02-25 03:35:33'),
(2689, 26, 2, '2026-02-25 03:35:33'),
(3120, 72, 1, '2026-02-25 04:08:23'),
(3121, 71, 1, '2026-02-25 04:08:23'),
(3203, 73, 5, '2026-02-25 04:10:23'),
(3213, 73, 2, '2026-02-25 04:11:00'),
(3238, 25, 2, '2026-02-25 04:11:06'),
(3239, 21, 2, '2026-02-25 04:11:06'),
(3240, 9, 2, '2026-02-25 04:11:06'),
(3251, 74, 2, '2026-02-25 04:11:34'),
(3329, 73, 1, '2026-02-25 04:13:06'),
(3335, 74, 1, '2026-02-25 04:13:08'),
(3422, 74, 5, '2026-02-25 04:18:54');

-- --------------------------------------------------------

--
-- 表的结构 `note`
--

CREATE TABLE IF NOT EXISTS `note` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `category_id` int(11) NOT NULL,
  `title` varchar(255) NOT NULL,
  `content` text CHARACTER SET utf8mb4,
  `user_id` int(11) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`)
) ENGINE=MyISAM  DEFAULT CHARSET=utf8 AUTO_INCREMENT=61 ;

--
-- 转存表中的数据 `note`
--

INSERT INTO `note` (`id`, `category_id`, `title`, `content`, `user_id`, `created_at`, `updated_at`) VALUES
(29, 1, 'V1.0.3版本 增加小程序用户点击登录成功 功能 1月30日', '33333333eweqeqweqe', 5, '2026-01-30 03:46:29', '2026-01-30 03:46:29'),
(28, 1, 'V1.0.2版本 增加OneNote功能 1月29日', '2311111111111111111第28条', 5, '2026-01-29 10:16:42', '2026-01-29 10:16:42'),
(27, 1, 'V1.0.1版本 增加四象限小程序功能 1月27日', '3213131313131313', 5, '2026-01-29 10:16:04', '2026-01-29 10:16:04'),
(26, 1, 'V1.0.0版本 增加四象限的功能 1月26日', '', 5, '2026-01-29 10:14:46', '2026-01-29 10:14:46'),
(30, 2, '文件命名规范', '1、文件名称和数据表结构要保持一致\n表结构+py\n表架构+html\n表结构+js\n列表页：表架构+list\n详情页：表架构+detail\n\n2、相关方法名\n插入：insert+表名称\n编辑：edit+表名称\n删除：delete+表名称\n\n3、模板\nID:表名称+app\n\n4、数据处理命名\n获取多条数据：get_表名称_all\n获取一条数据：get_表名称_one\n删除一条数据：delete_表名称_one\n删除多条数据：delete_表名称_all\n插入一条数据：insert_表名称_one\n插入多条数据：insert_表名称_all\n\n\n\n\n\n\n\n', 5, '2026-01-30 07:01:35', '2026-01-30 07:01:35'),
(17, 4, '测试第10遍', '', 5, '2026-01-29 09:57:04', '2026-01-29 09:57:04'),
(18, 4, '测试第11遍', '', 5, '2026-01-29 09:58:38', '2026-01-29 09:58:38'),
(19, 4, '12', '', 5, '2026-01-29 09:59:08', '2026-01-29 09:59:08'),
(20, 4, '13', '', 5, '2026-01-29 09:59:14', '2026-01-29 09:59:14'),
(21, 4, '14', '', 5, '2026-01-29 09:59:28', '2026-01-29 09:59:28'),
(22, 4, '15', '', 5, '2026-01-29 10:01:11', '2026-01-29 10:01:11'),
(23, 4, '16', '', 5, '2026-01-29 10:01:59', '2026-01-29 10:01:59'),
(24, 4, '17', '', 5, '2026-01-29 10:02:03', '2026-01-29 10:02:03'),
(25, 4, '18', '', 5, '2026-01-29 10:02:33', '2026-01-29 10:02:33'),
(32, 6, '我的第一条标题', '我的第一条内容', 2, '2026-01-31 02:19:31', '2026-01-31 02:19:31'),
(41, 1, 'V1.0.4版本 修改已知bug', '1、修复左侧导航栏选中的问题\n2、修复页脚不出现的问题\n3、登录页面增加轮播特效', 5, '2026-01-31 08:07:24', '2026-01-31 08:07:24'),
(44, 12, '测试内容', '', 5, '2026-02-02 04:22:07', '2026-02-02 04:22:07'),
(45, 1, 'V2.0.0 增加朋友圈功能', '1、朋友圈功能\n2、好友列表\n3、个人主页\n4、点赞，评论页面', 5, '2026-02-03 07:19:50', '2026-02-03 07:19:50'),
(46, 1, 'V2.0.1 增加问题反馈，微信登录，任务统计功能', '', 5, '2026-02-04 03:02:32', '2026-02-04 03:02:32'),
(47, 1, 'V3.0.0 增加商城系统', 'V3.0.0 增加商城系统', 5, '2026-02-04 06:57:23', '2026-02-04 06:57:23'),
(48, 1, 'V3.0.1 增加用户成就分体系', '2222', 5, '2026-02-04 08:39:29', '2026-02-04 08:39:29'),
(49, 13, '修复ONEnote 文本区域 光标乱跳', '修复ONEnote 文本区域 光标乱跳xiuxi', 5, '2026-02-04 08:45:45', '2026-02-04 08:45:45'),
(50, 13, '修复个人主页 删除哦动态内容，未操作弹框，就提示删除成功', '', 5, '2026-02-04 08:46:27', '2026-02-04 08:46:27'),
(51, 14, '测试内容', '<b>修复ONEnote 文</b>本区域<i> 刷新内容丢失</i><div><i><br></i></div>', 1, '2026-02-04 08:56:16', '2026-02-04 08:56:16'),
(52, 13, '修复ONEnote 文本区域 刷新内容丢失', '修复ONEnote 文本区域 刷新内容丢失', 5, '2026-02-04 09:15:26', '2026-02-04 09:15:26'),
(53, 2, 'Git 分支', '<div>创建分支流程：</div><div>1. 更新master → 2. 创建新分支 → 3. 开发提交 → 4. 推送到远程</div><div><br></div><div>合并分支流程：</div><div>1. 提交分支所有更改 → 2. 切换到master → 3. 拉取最新master</div><div>4. 执行合并 → 5. 解决冲突(如有) → 6. 提交合并 → 7. 推送到远程</div><div><br></div><div><br></div><div>git merge --no-ff 分支名称 -m "Merge branch ''分支名称'' into master"</div><div><br></div>', 5, '2026-02-05 02:15:50', '2026-02-05 02:15:50'),
(54, 15, '关键运营功能缺失（按优先级排序）', '<div><b>### 1. 用户增长体系完全缺失 ⚠️</b></div><div>核心问题 ：没有用户获取和激活机制</div><div><br></div><div>缺失功能：</div><div><br></div><div>- 用户引导流程 - 新用户缺少产品价值认知引导</div><div>- 邀请奖励系统 - 没有病毒式传播机制</div><div>- 注册转化优化 - 注册流程缺乏优化</div><div>- 用户激活策略 - 缺少新用户激活路径</div><div>- 流失用户召回 - 没有用户流失预警和召回机制</div><div><br></div><div><b>### 2. 内容运营能力不足 ⚠️</b></div><div>核心问题 ：用户生成内容缺乏运营价值</div><div><br></div><div>缺失功能：</div><div><br></div><div>- 内容推荐算法 - 无法个性化展示内容</div><div>- 内容审核系统 - 用户内容质量无法管控</div><div>- 热门内容发现 - 缺少内容热度算法</div><div>- 内容分类标签 - 内容组织混乱</div><div>- 内容运营活动 - 缺少内容创作激励</div><div><br></div><div><b>### 3. 社区运营工具缺失 ⚠️</b></div><div><b>核心问题 ：社交功能缺乏运营支持</b></div><div><br></div><div>缺失功能：</div><div><br></div><div>- 社区管理后台 - 无法管理用户行为</div><div>- 用户等级体系 - 缺少用户激励</div><div>- 积分奖励系统 - 没有行为激励机制</div><div>- 社区规则管理 - 缺少行为规范</div><div>- 用户举报处理 - 没有投诉处理机制</div><div><br></div><div><b>### 4. 数据分析能力薄弱 ⚠️</b></div><div>核心问题 ：运营决策缺乏数据支持</div><div><br></div><div>缺失功能：</div><div><br></div><div>- 用户行为分析 - 无法追踪用户行为路径</div><div>- 业务数据仪表板 - 缺少关键指标监控</div><div>- A/B测试系统 - 无法进行产品优化测试</div><div>- 用户分群分析 - 无法进行精细化运营</div><div>- 数据导出工具 - 无法进行深度数据分析</div><div><br></div><div><b>### 5. 营销推广工具缺失 ⚠️</b></div><div>核心问题 ：没有有效的推广手段</div><div><br></div><div>缺失功能：</div><div><br></div><div>- 营销活动系统 - 无法创建运营活动</div><div>- 推送通知系统 - 无法触达用户</div><div>- 邮件营销工具 - 缺少邮件营销能力</div><div>- 社交媒体集成 - 无法利用社交平台推广</div><div>- 优惠券系统 - 缺少用户激励工具</div><div>### 6. 安全和合规风险 ⚠️</div><div>核心问题 ：运营安全存在隐患</div><div><br></div><div>缺失功能：</div><div><br></div><div>- 数据备份恢复 - 运营数据安全无保障</div><div>- 隐私合规管理 - 用户数据保护不足</div><div>- 安全审计日志 - 操作行为无法追溯</div><div>- API调用限制 - 存在被刷风险</div><div>- 敏感信息加密 - 用户隐私保护不足</div><div><br></div><div>## ? 运营专家建议</div><div>### 第一阶段：基础运营能力建设（1-2个月）</div><div>1. 用户增长体系 - 建立完整的用户获取和激活流程</div><div>2. 内容运营工具 - 构建内容管理和推荐系统</div><div>3. 数据分析基础 - 建立关键指标监控体系</div><div><br></div><div>### 第二阶段：精细化运营能力（2-3个月）</div><div>1. 社区运营工具 - 完善用户管理和激励机制</div><div>2. 营销推广系统 - 建立多渠道推广能力</div><div>3. 安全合规体系 - 确保运营安全合规</div><div>### 第三阶段：数据驱动运营（3-4个月）</div><div>1. 高级分析能力 - 建立数据驱动决策体系</div><div>2. 个性化运营 - 实现用户精细化运营</div><div>3. 自动化运营 - 建立运营自动化流程</div>', 5, '2026-02-05 03:53:13', '2026-02-05 03:53:13'),
(55, 16, '2026.2.6-3.1.3版本', '1、创建手机动态页面<div>2、增加后台管理员模块</div><div>3、页面命名和方法全部改成下划线 _</div><div>4、动态访问增加浏览数+1</div><div><br></div><div><br></div>', 5, '2026-02-06 01:43:41', '2026-02-06 01:43:41'),
(56, 16, '2026.2.7-3.1.4版本', '3.1.4版本<br>1、MOOD 模块将手机端的逻辑剥离出来<div>2、TASKA&nbsp;<span style="background-color: transparent;">模块将手机端的逻辑剥离出来</span></div><div><span style="background-color: transparent;">3、两个模块进行融合，增加私信功能等</span></div>', 5, '2026-02-06 09:03:40', '2026-02-06 09:03:40'),
(57, 15, '交互体验', '<div><br></div><div><div>## 心情模块 (Mood) 用户体验分析</div><div><br></div><div>### ❌ 缺失功能及改进建议&nbsp;</div><div>1. 动态内容增强</div><div>- 缺少话题标签（#话题）</div><div>- 无法@提及好友</div><div><br></div><div>2. 图片编辑功能</div><div>- 上传图片无法裁剪、滤镜</div><div><br></div><div>3. 动态置顶功能</div><div>- 无法置顶重要动态</div><div><br></div><div>4. 评论回复增强</div><div>- 无法回复评论中的评论</div><div><br></div><div><div>5. 动态举报功能</div><div>- 虽然有举报菜单，但举报功能未完整实现</div></div><div><br></div><div>## ? 通用改进建议&nbsp;</div><div>1. 离线支持</div><div>- 无网络时无法查看内容</div><div><br></div><div>2. 加载状态优化</div><div>- 骨架屏加载效果</div><div><br></div><div>3. 错误处理</div><div>- 网络错误提示不够友好</div><div><br></div><div>4. 数据同步</div><div>- 多设备数据同步状态不明确</div><div><br></div><div>5. 引导教程</div><div>- 新用户没有使用引导</div><div><br></div><div><br></div><br><br></div>', 5, '2026-02-07 09:13:46', '2026-02-07 09:13:46'),
(59, 17, '2026目标', '<p><strong>学习目标</strong></p>\n<p>1.12本书（已读2篇，还剩<strong>10</strong>篇）</p>\n<p>2.100篇视频（已发布6篇，还剩<strong>94</strong>篇）</p>\n<p>3.AI相关</p>\n<p>4.播放量500万（227头条+15视频号+15搜狐万，还剩<strong>243</strong>万）</p>\n<p>5.python学习 进度50%</p><p><br></p>\n<p><strong>工作目标</strong></p>\n<p>1.项目投资</p>\n<p>2.行业文章12篇<mark>（已写11篇，还剩1篇）</mark></p><p><mark><br></mark></p>\n<p><strong>生活目标</strong></p>\n<p>1.买纯电（小鹏P7+，比亚迪）</p>\n<p>2.全家旅游一次</p>\n<p>3.徒步50公里（已完成0公里）</p>\n<p>4.全网粉丝 10000 （还差7000）</p>\n<p>5.里程数（已完成100公里，还差900公里）</p>', 5, '2026-02-25 01:17:24', '2026-02-25 01:17:24'),
(60, 1, 'V3.1.6 增加广告模块，修改关注逻辑，', '', 5, '2026-02-25 08:54:50', '2026-02-25 08:54:50'),
(58, 16, '2026.2.7 -  3.1.5版本', '1、手机端 增加一个统计选项卡<div>2、手机端</div>', 5, '2026-02-07 09:28:12', '2026-02-07 09:28:12');

-- --------------------------------------------------------

--
-- 表的结构 `note_category`
--

CREATE TABLE IF NOT EXISTS `note_category` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `icon` varchar(255) NOT NULL,
  `user_id` int(11) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`)
) ENGINE=MyISAM  DEFAULT CHARSET=utf8 AUTO_INCREMENT=18 ;

--
-- 转存表中的数据 `note_category`
--

INSERT INTO `note_category` (`id`, `title`, `icon`, `user_id`, `created_at`, `updated_at`) VALUES
(1, '版本更新日志', '', 5, '2026-01-29 03:37:02', '0000-00-00 00:00:00'),
(2, '代码规范', '', 5, '2026-01-29 03:37:02', '0000-00-00 00:00:00'),
(12, '测试分类', '?', 5, '2026-02-02 04:22:01', '0000-00-00 00:00:00'),
(6, '我的分类', '?', 2, '2026-01-31 02:19:17', '0000-00-00 00:00:00'),
(13, 'bug修复', '?', 5, '2026-02-04 08:45:16', '0000-00-00 00:00:00'),
(14, '测试分类', '?', 1, '2026-02-04 08:56:12', '0000-00-00 00:00:00'),
(15, '运营需求', '?', 5, '2026-02-05 03:53:09', '0000-00-00 00:00:00'),
(16, 'AI创建', '?', 5, '2026-02-06 01:43:34', '0000-00-00 00:00:00'),
(17, '2026目标', '?', 5, '2026-02-25 01:17:07', '0000-00-00 00:00:00');

-- --------------------------------------------------------

--
-- 表的结构 `shop_addresses`
--

CREATE TABLE IF NOT EXISTS `shop_addresses` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL COMMENT '�û�ID',
  `consignee` varchar(50) NOT NULL COMMENT '�ջ���',
  `phone` varchar(20) NOT NULL COMMENT '�ֻ���',
  `province` varchar(50) NOT NULL COMMENT 'ʡ��',
  `city` varchar(50) NOT NULL COMMENT '����',
  `district` varchar(50) NOT NULL COMMENT '����',
  `detail_address` varchar(200) NOT NULL COMMENT '��ϸ��ַ',
  `is_default` tinyint(4) DEFAULT '0' COMMENT '�Ƿ�Ĭ�ϵ�ַ',
  `status` tinyint(4) DEFAULT '1' COMMENT '״̬',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00' COMMENT '����ʱ��',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_is_default` (`is_default`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 COMMENT='�û���ַ��' AUTO_INCREMENT=3 ;

--
-- 转存表中的数据 `shop_addresses`
--

INSERT INTO `shop_addresses` (`id`, `user_id`, `consignee`, `phone`, `province`, `city`, `district`, `detail_address`, `is_default`, `status`, `created_at`, `updated_at`) VALUES
(1, 1, '张三', '13800138000', '北京市', '北京市', '朝阳区', '朝阳门外大街1号', 1, 1, '2026-02-04 06:38:40', '0000-00-00 00:00:00'),
(2, 1, '李四', '13900139000', '上海市', '上海市', '浦东新区', '陆家嘴金融中心', 0, 1, '2026-02-04 06:38:40', '0000-00-00 00:00:00');

-- --------------------------------------------------------

--
-- 表的结构 `shop_carts`
--

CREATE TABLE IF NOT EXISTS `shop_carts` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL COMMENT '�û�ID',
  `product_id` int(11) NOT NULL COMMENT '��ƷID',
  `sku_id` int(11) DEFAULT NULL COMMENT '���ID',
  `quantity` int(11) NOT NULL DEFAULT '1' COMMENT '����',
  `selected` tinyint(4) DEFAULT '1' COMMENT '�Ƿ�ѡ��',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00' COMMENT '����ʱ��',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_product_sku` (`user_id`,`product_id`,`sku_id`),
  KEY `idx_user_id` (`user_id`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 COMMENT='���ﳵ��' AUTO_INCREMENT=6 ;

--
-- 转存表中的数据 `shop_carts`
--

INSERT INTO `shop_carts` (`id`, `user_id`, `product_id`, `sku_id`, `quantity`, `selected`, `created_at`, `updated_at`) VALUES
(1, 5, 4, NULL, 1, 1, '2026-02-04 07:04:45', '0000-00-00 00:00:00'),
(2, 5, 2, NULL, 1, 1, '2026-02-04 07:04:59', '0000-00-00 00:00:00'),
(3, 5, 1, NULL, 1, 1, '2026-02-04 07:05:00', '0000-00-00 00:00:00'),
(4, 5, 4, NULL, 1, 1, '2026-02-04 07:06:11', '0000-00-00 00:00:00'),
(5, 5, 2, NULL, 1, 1, '2026-02-04 07:06:13', '0000-00-00 00:00:00');

-- --------------------------------------------------------

--
-- 表的结构 `shop_categories`
--

CREATE TABLE IF NOT EXISTS `shop_categories` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL COMMENT '��������',
  `parent_id` int(11) DEFAULT '0' COMMENT '��������ID',
  `sort_order` int(11) DEFAULT '0' COMMENT '����',
  `status` tinyint(4) DEFAULT '1' COMMENT '״̬��0-���ã�1-����',
  `image` varchar(255) DEFAULT NULL COMMENT '����ͼƬ',
  `description` text COMMENT '��������',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00' COMMENT '����ʱ��',
  PRIMARY KEY (`id`),
  KEY `idx_parent_id` (`parent_id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 COMMENT='��Ʒ�����' AUTO_INCREMENT=8 ;

--
-- 转存表中的数据 `shop_categories`
--

INSERT INTO `shop_categories` (`id`, `name`, `parent_id`, `sort_order`, `status`, `image`, `description`, `created_at`, `updated_at`) VALUES
(1, 'Electronics', 0, 1, 1, NULL, NULL, '2026-02-04 04:17:18', '0000-00-00 00:00:00'),
(2, 'Clothing', 0, 2, 1, NULL, NULL, '2026-02-04 04:17:18', '0000-00-00 00:00:00'),
(3, 'Home & Living', 0, 3, 1, NULL, NULL, '2026-02-04 04:17:18', '0000-00-00 00:00:00'),
(4, 'Food & Beverage', 0, 4, 1, NULL, NULL, '2026-02-04 04:17:18', '0000-00-00 00:00:00'),
(5, 'Mobile Phones', 1, 1, 1, NULL, NULL, '2026-02-04 04:17:18', '0000-00-00 00:00:00'),
(6, 'Computers', 1, 2, 1, NULL, NULL, '2026-02-04 04:17:18', '0000-00-00 00:00:00'),
(7, 'Men''s Clothing', 2, 1, 1, NULL, NULL, '2026-02-04 04:17:18', '0000-00-00 00:00:00');

-- --------------------------------------------------------

--
-- 表的结构 `shop_orders`
--

CREATE TABLE IF NOT EXISTS `shop_orders` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `order_no` varchar(50) NOT NULL COMMENT '������',
  `user_id` int(11) NOT NULL COMMENT '�û�ID',
  `total_amount` decimal(10,2) NOT NULL COMMENT '�����ܽ��',
  `pay_amount` decimal(10,2) NOT NULL COMMENT 'ʵ�����',
  `address_id` int(11) NOT NULL COMMENT '�ջ���ַID',
  `consignee` varchar(50) NOT NULL COMMENT '�ջ���',
  `phone` varchar(20) NOT NULL COMMENT '�ֻ���',
  `address` text NOT NULL COMMENT '�ջ���ַ',
  `status` tinyint(4) DEFAULT '0' COMMENT '����״̬��0-��֧����1-��֧����2-�ѷ�����3-����ɣ�4-��ȡ��',
  `pay_status` tinyint(4) DEFAULT '0' COMMENT '֧��״̬��0-δ֧����1-��֧��',
  `pay_time` timestamp NULL DEFAULT NULL COMMENT '֧��ʱ��',
  `pay_type` varchar(20) DEFAULT NULL COMMENT '֧����ʽ',
  `remark` varchar(500) DEFAULT NULL COMMENT '������ע',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00' COMMENT '����ʱ��',
  PRIMARY KEY (`id`),
  UNIQUE KEY `order_no` (`order_no`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_order_no` (`order_no`),
  KEY `idx_status` (`status`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='������' AUTO_INCREMENT=1 ;

-- --------------------------------------------------------

--
-- 表的结构 `shop_order_items`
--

CREATE TABLE IF NOT EXISTS `shop_order_items` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `order_id` int(11) NOT NULL COMMENT '����ID',
  `product_id` int(11) NOT NULL COMMENT '��ƷID',
  `sku_id` int(11) DEFAULT NULL COMMENT '���ID',
  `product_name` varchar(200) NOT NULL COMMENT '��Ʒ����',
  `product_image` varchar(255) NOT NULL COMMENT '��ƷͼƬ',
  `price` decimal(10,2) NOT NULL COMMENT '����',
  `quantity` int(11) NOT NULL COMMENT '����',
  `total_price` decimal(10,2) NOT NULL COMMENT '�ܼ�',
  `attributes` text COMMENT '�������',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_order_id` (`order_id`),
  KEY `idx_product_id` (`product_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='������Ʒ��' AUTO_INCREMENT=1 ;

-- --------------------------------------------------------

--
-- 表的结构 `shop_payments`
--

CREATE TABLE IF NOT EXISTS `shop_payments` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `order_id` int(11) NOT NULL COMMENT '����ID',
  `payment_no` varchar(50) NOT NULL COMMENT '֧����ˮ��',
  `amount` decimal(10,2) NOT NULL COMMENT '֧�����',
  `pay_type` varchar(20) NOT NULL COMMENT '֧����ʽ',
  `status` tinyint(4) DEFAULT '0' COMMENT '֧��״̬��0-��֧����1-֧���ɹ���2-֧��ʧ��',
  `pay_time` timestamp NULL DEFAULT NULL COMMENT '֧��ʱ��',
  `transaction_id` varchar(100) DEFAULT NULL COMMENT '���������׺�',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00' COMMENT '����ʱ��',
  PRIMARY KEY (`id`),
  UNIQUE KEY `payment_no` (`payment_no`),
  KEY `idx_order_id` (`order_id`),
  KEY `idx_payment_no` (`payment_no`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='֧����¼��' AUTO_INCREMENT=1 ;

-- --------------------------------------------------------

--
-- 表的结构 `shop_products`
--

CREATE TABLE IF NOT EXISTS `shop_products` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(200) NOT NULL COMMENT '��Ʒ����',
  `category_id` int(11) NOT NULL COMMENT '����ID',
  `price` decimal(10,2) NOT NULL COMMENT '��Ʒ�۸�',
  `original_price` decimal(10,2) DEFAULT NULL COMMENT 'ԭ��',
  `stock` int(11) DEFAULT '0' COMMENT '�������',
  `sales` int(11) DEFAULT '0' COMMENT '����',
  `main_image` varchar(255) NOT NULL COMMENT '��ͼ',
  `images` text COMMENT '��ƷͼƬ�б�(JSON��ʽ)',
  `description` text COMMENT '��Ʒ����',
  `detail` text COMMENT '��Ʒ����',
  `status` tinyint(4) DEFAULT '1' COMMENT '״̬��0-�¼ܣ�1-�ϼ�',
  `is_hot` tinyint(4) DEFAULT '0' COMMENT '�Ƿ�����',
  `is_recommend` tinyint(4) DEFAULT '0' COMMENT '�Ƿ��Ƽ�',
  `sort_order` int(11) DEFAULT '0' COMMENT '����',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00' COMMENT '����ʱ��',
  PRIMARY KEY (`id`),
  KEY `idx_category_id` (`category_id`),
  KEY `idx_status` (`status`),
  KEY `idx_is_hot` (`is_hot`),
  KEY `idx_is_recommend` (`is_recommend`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 COMMENT='��Ʒ��' AUTO_INCREMENT=6 ;

--
-- 转存表中的数据 `shop_products`
--

INSERT INTO `shop_products` (`id`, `name`, `category_id`, `price`, `original_price`, `stock`, `sales`, `main_image`, `images`, `description`, `detail`, `status`, `is_hot`, `is_recommend`, `sort_order`, `created_at`, `updated_at`) VALUES
(1, 'iPhone 15 Pro', 1, '7999.00', '8999.00', 50, 150, '/static/images/products/iphone15.jpg', NULL, '最新款iPhone 15 Pro，搭载A17 Pro芯片', NULL, 1, 1, 0, 0, '2026-02-04 06:38:19', '0000-00-00 00:00:00'),
(2, 'MacBook Pro 14英寸', 2, '12999.00', '14999.00', 30, 80, '/static/images/products/macbook.jpg', NULL, 'M3芯片，14英寸Liquid视网膜XDR显示屏', NULL, 1, 1, 0, 0, '2026-02-04 06:38:19', '0000-00-00 00:00:00'),
(3, '索尼4K电视', 3, '5999.00', '6999.00', 25, 45, '/static/images/products/tv.jpg', NULL, '65英寸4K超高清智能电视', NULL, 1, 0, 0, 0, '2026-02-04 06:38:19', '0000-00-00 00:00:00'),
(4, '耐克运动鞋', 4, '699.00', '899.00', 100, 200, '/static/images/products/shoes.jpg', NULL, '舒适透气运动鞋，适合日常穿着', NULL, 1, 1, 0, 0, '2026-02-04 06:38:19', '0000-00-00 00:00:00'),
(5, '进口车厘子', 5, '89.00', '129.00', 500, 300, '/static/images/products/cherry.jpg', NULL, '智利进口车厘子，新鲜直达', NULL, 1, 0, 0, 0, '2026-02-04 06:38:19', '0000-00-00 00:00:00');

-- --------------------------------------------------------

--
-- 表的结构 `shop_product_skus`
--

CREATE TABLE IF NOT EXISTS `shop_product_skus` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `product_id` int(11) NOT NULL COMMENT '��ƷID',
  `sku_code` varchar(100) DEFAULT NULL COMMENT 'SKU����',
  `attributes` text COMMENT '�������(JSON��ʽ)',
  `price` decimal(10,2) NOT NULL COMMENT '�۸�',
  `stock` int(11) DEFAULT '0' COMMENT '���',
  `image` varchar(255) DEFAULT NULL COMMENT '���ͼƬ',
  `status` tinyint(4) DEFAULT '1' COMMENT '״̬',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00' COMMENT '����ʱ��',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_product_sku` (`product_id`,`sku_code`),
  KEY `idx_product_id` (`product_id`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 COMMENT='��Ʒ����' AUTO_INCREMENT=6 ;

--
-- 转存表中的数据 `shop_product_skus`
--

INSERT INTO `shop_product_skus` (`id`, `product_id`, `sku_code`, `attributes`, `price`, `stock`, `image`, `status`, `created_at`, `updated_at`) VALUES
(1, 1, 'IP15P-BLK-128', '{"颜色": "深空黑", "存储": "128GB"}', '7999.00', 20, NULL, 1, '2026-02-04 06:38:19', '0000-00-00 00:00:00'),
(2, 1, 'IP15P-SIL-256', '{"颜色": "银色", "存储": "256GB"}', '8999.00', 15, NULL, 1, '2026-02-04 06:38:19', '0000-00-00 00:00:00'),
(3, 1, 'IP15P-GLD-512', '{"颜色": "金色", "存储": "512GB"}', '10999.00', 10, NULL, 1, '2026-02-04 06:38:19', '0000-00-00 00:00:00'),
(4, 2, 'MBP14-GRY-512', '{"颜色": "深空灰", "存储": "512GB"}', '12999.00', 15, NULL, 1, '2026-02-04 06:38:19', '0000-00-00 00:00:00'),
(5, 2, 'MBP14-SIL-1T', '{"颜色": "银色", "存储": "1TB"}', '14999.00', 10, NULL, 1, '2026-02-04 06:38:19', '0000-00-00 00:00:00');

-- --------------------------------------------------------

--
-- 表的结构 `system_users`
--

CREATE TABLE IF NOT EXISTS `system_users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `salt` varchar(255) NOT NULL,
  `role` varchar(20) NOT NULL DEFAULT 'admin',
  `status` varchar(20) NOT NULL DEFAULT 'active',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00',
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 AUTO_INCREMENT=2 ;

--
-- 转存表中的数据 `system_users`
--

INSERT INTO `system_users` (`id`, `username`, `password`, `salt`, `role`, `status`, `created_at`, `updated_at`) VALUES
(1, 'admin', '2daceebc4e31654d326ae7889b397ed50ff7e5afff374d1f89525865fd87efe0', 'admin', 'admin', 'active', '2026-02-05 07:41:06', '0000-00-00 00:00:00');

-- --------------------------------------------------------

--
-- 表的结构 `tasks`
--

CREATE TABLE IF NOT EXISTS `tasks` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `title` varchar(255) NOT NULL,
  `content` text,
  `quadrant` enum('1','2','3','4') NOT NULL COMMENT '1:重要紧急, 2:重要不紧急, 3:紧急不重要, 4:不紧急不重要',
  `due_date` date DEFAULT '0000-00-00',
  `completed` tinyint(1) DEFAULT '0',
  `user_id` int(11) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_quadrant` (`quadrant`),
  KEY `idx_completed` (`completed`),
  KEY `idx_user_completed` (`user_id`,`completed`),
  KEY `idx_updated_at` (`updated_at`),
  KEY `idx_due_date` (`due_date`)
) ENGINE=MyISAM  DEFAULT CHARSET=utf8 AUTO_INCREMENT=126 ;

--
-- 转存表中的数据 `tasks`
--

INSERT INTO `tasks` (`id`, `title`, `content`, `quadrant`, `due_date`, `completed`, `user_id`, `created_at`, `updated_at`) VALUES
(1, '产品，家居，运营一篇1', '', '1', '2026-01-28', 1, 1, '2026-01-20 10:30:04', '0000-00-00 00:00:00'),
(2, '我的任务', '', '1', '2026-01-21', 1, 3, '2026-01-21 03:20:21', '0000-00-00 00:00:00'),
(3, 'shuaixxxx', '', '1', '2026-01-14', 0, 3, '2026-01-21 03:24:27', '0000-00-00 00:00:00'),
(4, '产品，家居，运营一篇', '产品，家居，运营一篇', '2', '2026-01-22', 1, 4, '2026-01-21 03:35:33', '0000-00-00 00:00:00'),
(5, '奇怪32222', '', '2', '2026-01-30', 0, 4, '2026-01-21 03:45:22', '0000-00-00 00:00:00'),
(6, '2222333', '2222', '1', '2026-01-31', 1, 4, '2026-01-21 03:50:33', '0000-00-00 00:00:00'),
(7, 'python 用户登录完成', 'python 用户登录完成', '1', '2026-01-31', 1, 4, '2026-01-21 08:20:51', '0000-00-00 00:00:00'),
(8, '31312', '321313', '1', '2025-12-26', 0, 4, '2026-01-22 05:03:40', '0000-00-00 00:00:00'),
(13, '产品，家居，运营一篇', '产品，家居，运营一篇', '3', '2026-01-22', 1, 5, '2026-01-22 09:37:50', '0000-00-00 00:00:00'),
(14, '剥离弹框公共信息', '剥离弹框信息', '1', '2026-01-22', 1, 5, '2026-01-22 09:38:40', '0000-00-00 00:00:00'),
(15, '增加时间的显示', '', '4', '2026-01-23', 1, 5, '2026-01-22 09:39:46', '0000-00-00 00:00:00'),
(16, '增加点击标题可直接修改的功能', '增加点击标题可直接修改的功能', '4', '2026-01-23', 0, 5, '2026-01-22 09:40:31', '0000-00-00 00:00:00'),
(17, '增加逾期弹框提醒', '增加逾期弹框提醒', '2', '2026-01-23', 1, 5, '2026-01-22 09:41:17', '0000-00-00 00:00:00'),
(18, '增加列表分页获取功能', '', '1', '2026-01-23', 1, 5, '2026-01-22 09:42:37', '0000-00-00 00:00:00'),
(19, '修复时间 提交或者显示的BUG', '', '4', NULL, 1, 5, '2026-01-22 09:44:08', '0000-00-00 00:00:00'),
(20, '产品，运营，家居一篇', '', '3', '2026-01-22', 1, 5, '2026-01-22 09:44:36', '0000-00-00 00:00:00'),
(21, '产品，运营，家居一篇', '产品，运营，家居一篇', '3', '2026-01-22', 1, 5, '2026-01-22 09:44:47', '0000-00-00 00:00:00'),
(22, '视频一篇', '视频一篇', '3', '2026-01-23', 1, 5, '2026-01-22 09:44:59', '0000-00-00 00:00:00'),
(23, '修复创建时间不正确的BUG', '', '1', '2026-01-23', 1, 5, '2026-01-22 09:45:41', '0000-00-00 00:00:00'),
(24, '增加分页的BUG 修复', '', '4', '2026-01-23', 1, 5, '2026-01-22 10:34:44', '0000-00-00 00:00:00'),
(29, '修正排序功能 按照已完成和ID倒序', '修正排序功能 按照已完成和ID倒序', '4', '2026-01-23', 1, 5, '2026-01-23 01:42:30', '0000-00-00 00:00:00'),
(26, '修复分页的bug,第2页的数据不对', '', '4', '2026-01-23', 1, 5, '2026-01-22 10:39:19', '0000-00-00 00:00:00'),
(27, '增加左边栏代码', '增加左边栏代码', '1', '2026-01-23', 1, 5, '2026-01-23 01:40:01', '0000-00-00 00:00:00'),
(28, '公共页面引用', '公共页面引用', '2', '2026-01-23', 1, 5, '2026-01-23 01:40:19', '0000-00-00 00:00:00'),
(30, '修复象限页 没有按照完成状态排序 的BUG', '修复象限页 没有按照完成状态排序 的BUG', '2', '2026-01-26', 1, 5, '2026-01-23 06:31:46', '0000-00-00 00:00:00'),
(31, '产品，家居，运营一篇', '产品，家居，运营一篇', '3', '2026-01-23', 1, 5, '2026-01-23 06:34:01', '0000-00-00 00:00:00'),
(32, '增加统计报表', '', '4', '2026-01-27', 1, 5, '2026-01-23 07:12:50', '2026-02-04 03:13:31'),
(33, '增加逾期数量判断', '', '1', '2026-01-23', 1, 5, '2026-01-23 07:13:07', '0000-00-00 00:00:00'),
(34, '修复用全局变量的思想，显示用户名称', '用全局变量的思想，显示用户名称', '1', '2026-01-26', 1, 5, '2026-01-23 09:28:58', '0000-00-00 00:00:00'),
(35, '增加版本控制', '', '1', '2026-01-26', 1, 5, '2026-01-26 01:24:22', '0000-00-00 00:00:00'),
(36, '产品，家居，运营一篇', '', '3', '2026-01-26', 1, 5, '2026-01-26 01:24:39', '0000-00-00 00:00:00'),
(37, '修复逾期无法弹出的问题', '', '4', '2026-01-31', 1, 5, '2026-01-26 01:25:22', '0000-00-00 00:00:00'),
(38, '小程序代码研究', '', '3', '2026-01-31', 1, 5, '2026-01-26 04:03:39', '0000-00-00 00:00:00'),
(39, '产品，家居，运营一篇', '产品，家居，运营一篇', '3', '2026-01-26', 1, 5, '2026-01-26 09:38:45', '0000-00-00 00:00:00'),
(40, '修复各个页面未登录还显示的BUG', '', '4', '2026-01-27', 1, 5, '2026-01-26 09:56:40', '0000-00-00 00:00:00'),
(41, '修正页面加载的判断 V-IF语句', '', '4', '2026-01-28', 1, 5, '2026-01-26 09:57:00', '0000-00-00 00:00:00'),
(42, '修复没有备注信息，按钮偏移的问题', '', '4', '2026-01-31', 0, 5, '2026-01-26 09:58:32', '0000-00-00 00:00:00'),
(43, '产品，家居，运营一篇', '', '3', '2026-01-20', 1, 5, '2026-01-27 02:40:46', '0000-00-00 00:00:00'),
(44, '写一个常规的增删查改，不用AJAX', '放弃，不好看也不大匹配', '3', '2026-01-26', 1, 5, '2026-01-27 03:10:13', '0000-00-00 00:00:00'),
(45, '产品，家居，运营一篇', '', '3', '2026-01-27', 1, 5, '2026-01-27 03:10:32', '0000-00-00 00:00:00'),
(46, '修复公共页脚页消失的BUG', '', '4', '2026-01-27', 1, 5, '2026-01-27 09:42:39', '0000-00-00 00:00:00'),
(47, '小程序 登录页面', '', '3', '2026-01-28', 1, 5, '2026-01-28 08:18:45', '0000-00-00 00:00:00'),
(48, '产品，家居，运营一篇', '', '3', '2026-01-28', 1, 5, '2026-01-28 08:19:01', '0000-00-00 00:00:00'),
(49, '增加ONEnote模块', '', '1', '2026-01-29', 1, 5, '2026-01-29 07:57:47', '0000-00-00 00:00:00'),
(50, '修复ONEnote的编辑 内容无法更新的BUG', '', '3', '2026-01-29', 1, 5, '2026-01-29 07:58:29', '0000-00-00 00:00:00'),
(51, '修复ONEnote 样式问题', '', '3', '2026-01-29', 1, 5, '2026-01-29 07:58:47', '0000-00-00 00:00:00'),
(52, '修复ONENOTE 用户失效的BUG', '', '3', '2026-01-29', 1, 5, '2026-01-29 07:59:09', '0000-00-00 00:00:00'),
(53, '产品，家居，运营一篇', '', '3', '2026-01-29', 1, 5, '2026-01-29 07:59:24', '0000-00-00 00:00:00'),
(54, 'ONENOTE增加左侧导航栏', '', '1', '2026-01-31', 1, 5, '2026-01-29 08:00:10', '0000-00-00 00:00:00'),
(55, '修正ONEnote分类添加框', '', '1', '2026-01-30', 1, 5, '2026-01-29 08:12:39', '0000-00-00 00:00:00'),
(56, '产品，家居，运营一篇', '', '1', '2026-01-30', 1, 5, '2026-01-30 05:51:33', '0000-00-00 00:00:00'),
(57, '测试时间是否正确', '', '3', '2026-01-31', 1, 5, '2026-01-30 06:37:46', '0000-00-00 00:00:00'),
(58, '增加 右下角 逾期弹框提醒5秒后消失', '', '1', '2026-01-30', 1, 5, '2026-01-30 06:50:45', '0000-00-00 00:00:00'),
(59, '清单增加用户判断', '', '2', '2026-01-31', 1, 5, '2026-01-31 01:21:00', '0000-00-00 00:00:00'),
(72, '完善朋友圈模块并修复相关BUG', '完善朋友圈模块并修复相关BUG', '1', '2026-02-03', 1, 5, '2026-02-02 07:16:42', '0000-00-00 00:00:00'),
(61, '产品，家居，运营一篇', '产品，家居，运营一篇', '3', '2026-01-31', 1, 5, '2026-01-31 02:28:11', '0000-00-00 00:00:00'),
(62, '修复ONEnote编辑器处理后文本 不正确显示的问题', '', '4', '2026-01-31', 1, 5, '2026-01-31 03:00:38', '0000-00-00 00:00:00'),
(63, '修正左侧栏选中样式失效问题', '', '2', '2026-01-31', 1, 5, '2026-01-31 05:45:49', '0000-00-00 00:00:00'),
(64, '增加一个防confirm弹框', '', '2', '2026-01-31', 1, 5, '2026-01-31 07:28:15', '0000-00-00 00:00:00'),
(65, '修正相关编写规范', '修正相关编写规范', '3', '2026-01-31', 0, 5, '2026-01-31 08:14:44', '0000-00-00 00:00:00'),
(66, '增加用户修改个人资料以及密码页面', '增加用户修改个人资料以及密码页面', '3', '2026-01-31', 1, 5, '2026-01-31 08:15:32', '0000-00-00 00:00:00'),
(67, '登录页面增加轮播图特效', '', '2', '2026-01-31', 1, 5, '2026-01-31 08:44:48', '0000-00-00 00:00:00'),
(68, '增加建议反馈功能', '增加建议反馈功能', '4', '2026-02-02', 1, 5, '2026-01-31 09:41:06', '2026-02-04 02:37:13'),
(69, '增加微信扫码登录功能', '', '4', '2026-02-04', 1, 5, '2026-01-31 09:41:55', '2026-02-04 03:13:47'),
(70, '增加打赏功能', '', '4', '2026-02-08', 1, 5, '2026-01-31 09:44:36', '2026-02-07 06:32:48'),
(71, '增加一个朋友圈功能', '增加一个朋友圈功能', '2', '2026-02-02', 1, 5, '2026-02-02 04:06:40', '0000-00-00 00:00:00'),
(73, '产品，家居，运营一篇', '', '1', '2026-02-02', 1, 5, '2026-02-02 07:17:02', '0000-00-00 00:00:00'),
(74, '部门月会', '部门月会', '1', '2026-02-02', 1, 5, '2026-02-02 07:17:19', '0000-00-00 00:00:00'),
(75, '朋友圈增加一个加好友的功能', '朋友圈增加一个加好友的功能', '1', '2026-02-02', 1, 5, '2026-02-02 07:33:19', '0000-00-00 00:00:00'),
(76, '朋友圈模块增加一个个人主页功能', '', '1', '2026-02-02', 1, 5, '2026-02-02 07:36:50', '0000-00-00 00:00:00'),
(77, '朋友圈个人主页加载页面 数据修正', '', '1', '2026-02-03', 1, 5, '2026-02-02 09:49:59', '0000-00-00 00:00:00'),
(78, '朋友圈 几个页面串联', '', '1', '2026-02-03', 1, 5, '2026-02-02 09:50:15', '0000-00-00 00:00:00'),
(79, '个人资料编辑修正', '个人资料编辑修正', '1', '2026-02-03', 1, 5, '2026-02-02 09:50:32', '2026-02-03 10:49:36'),
(80, '修正 朋友圈 相关弹框提醒', '', '1', '2026-02-03', 1, 5, '2026-02-02 09:51:11', '2026-02-04 03:09:59'),
(81, '朋友圈状态 悬浮框 好友的显示 BUG', '朋友圈状态 悬浮框 好友的显示 BUG', '4', '2026-02-03', 0, 5, '2026-02-03 04:34:34', '0000-00-00 00:00:00'),
(82, '朋友圈 相关链接修正', '', '1', '2026-02-03', 1, 5, '2026-02-03 04:34:49', '2026-02-03 10:49:32'),
(83, '朋友圈 进入非个人主页 不显示更换图标 BUG', '', '4', '2026-02-03', 0, 5, '2026-02-03 04:35:14', '0000-00-00 00:00:00'),
(84, '朋友圈 动态 TAB页选中修正', '朋友圈 动态 TAB页选中修正', '1', '2026-02-03', 1, 5, '2026-02-03 04:35:52', '2026-02-03 10:49:34'),
(85, '修复朋友圈-好友搜索的bug', '', '1', '2026-02-04', 1, 5, '2026-02-03 05:47:46', '2026-02-03 10:50:19'),
(86, '朋友圈增加全部可见，好友可见，私密功能', '朋友圈增加全部可见，好友可见，私密功能', '4', '2026-02-04', 1, 5, '2026-02-03 06:23:06', '2026-02-03 10:50:18'),
(87, '修复朋友圈上传9张照片提示报错的问题', '', '1', '2026-02-04', 1, 5, '2026-02-03 07:19:10', '2026-02-03 10:50:17'),
(88, '增加朋友圈删除功能', '', '2', '2026-02-04', 1, 5, '2026-02-03 07:27:58', '2026-02-03 10:50:16'),
(89, '增加用户微信扫描功能', '', '1', '2026-02-04', 1, 5, '2026-02-04 01:12:52', '2026-02-04 02:36:01'),
(90, 'ONENOTE 修正编辑器无法使用的问题', '', '1', '2026-02-04', 1, 5, '2026-02-04 03:00:28', '2026-02-04 03:13:35'),
(91, 'profile 增加一个上传图像 截取的功能， 不要直接上传原图', 'profile 增加一个上传图像 截取的功能， 不要直接上传原图', '1', '2026-02-04', 1, 5, '2026-02-04 03:25:16', '2026-02-04 05:42:35'),
(92, '增加商城系统基本功能', '增加商城系统', '1', '2026-02-07', 1, 5, '2026-02-04 03:54:15', '2026-02-04 05:45:48'),
(93, '完善商城系统', '完善商城系统', '4', '2026-02-07', 1, 5, '2026-02-04 05:46:07', '2026-02-07 06:48:06'),
(94, '增加找回密码功能', '', '1', '2026-02-04', 1, 5, '2026-02-04 05:54:53', '2026-02-04 05:54:53'),
(95, '增加邮箱验证的功能', '', '1', '2026-02-04', 1, 5, '2026-02-04 05:55:05', '2026-02-04 05:55:05'),
(96, '修改商城相关逻辑', '修改商城相关逻辑', '4', '2026-02-04', 0, 5, '2026-02-04 06:45:51', '2026-02-04 09:17:02'),
(97, '修复个人主页 删除哦动态内容，未操作弹框，就提示删除成功', '', '1', '2026-02-05', 1, 5, '2026-02-04 08:51:49', '2026-02-04 08:51:50'),
(98, '朋友圈 增加站内信功能', '', '1', '2026-02-04', 1, 5, '2026-02-04 09:01:47', '2026-02-04 09:01:47'),
(99, '朋友圈增加私信功能', '', '1', '2026-02-04', 1, 5, '2026-02-04 09:02:02', '2026-02-05 03:25:15'),
(100, '非常重要-解决GIT推送的问题', '', '1', '2026-02-04', 1, 5, '2026-02-04 10:05:42', '2026-02-04 10:08:47'),
(101, '研究学习git 分支处理', '研究学习git 分支处理', '1', '2026-02-05', 1, 5, '2026-02-05 02:15:19', '0000-00-00 00:00:00'),
(102, '左侧栏增加今日，7天，已逾期，已完成任务', '', '1', '2026-02-05', 1, 5, '2026-02-05 02:29:03', '2026-02-05 03:11:00'),
(103, 'CSS和JS引用 代码规范', '', '4', '2026-02-05', 1, 5, '2026-02-05 02:29:27', '2026-02-05 03:10:50'),
(104, '产品，家居，运营一篇', '', '4', '2026-02-05', 1, 5, '2026-02-05 02:29:40', '2026-02-05 03:11:20'),
(105, '完善左侧栏目', '', '1', '2026-02-05', 1, 5, '2026-02-05 03:40:43', '2026-02-05 03:40:50'),
(106, '发布动态时，增加违禁词不让提交！', '发布动态时，增加违禁词不让提交！', '1', '2026-02-05', 1, 5, '2026-02-05 03:45:18', '2026-02-05 03:55:30'),
(107, 'AI 增加管理后台', 'AI 增加管理后台', '1', '2026-02-05', 1, 5, '2026-02-05 06:07:34', '2026-02-05 06:07:34'),
(108, 'AI 增加手机页面', 'AI 增加手机页面', '1', '2026-02-05', 1, 5, '2026-02-05 07:06:51', '2026-02-05 07:06:51'),
(109, '管理后台问题调试', '', '1', '2026-02-05', 1, 5, '2026-02-05 08:38:39', '0000-00-00 00:00:00'),
(110, '任务手机页面调试', '', '1', '2026-02-05', 1, 5, '2026-02-05 08:38:57', '2026-02-05 09:13:18'),
(111, '修正后台页面问题', '修正后台页面问题', '1', '2026-02-05', 1, 5, '2026-02-05 10:27:45', '2026-02-05 10:27:45'),
(112, '增加动态手机端页面', '', '1', '2026-02-06', 1, 5, '2026-02-06 01:16:57', '0000-00-00 00:00:00'),
(113, '产品，家居，运营一篇', '', '4', '2026-02-06', 1, 5, '2026-02-06 05:43:43', '2026-02-06 05:43:43'),
(114, '把tasks和MOOD的手机逻辑全部剥离出来', '', '1', '2026-02-06', 1, 5, '2026-02-06 10:08:48', '0000-00-00 00:00:00'),
(119, '增加手机端开屏广告管理', '', '1', '2026-02-25', 1, 5, '2026-02-25 01:06:57', '2026-02-25 06:09:53'),
(120, '增加广告投放管理', '', '1', '2026-02-26', 1, 5, '2026-02-25 01:07:13', '2026-02-25 06:09:55'),
(118, '测试新增排第一', '', '1', '2026-02-14', 1, 5, '2026-02-07 04:27:13', '2026-02-07 06:53:25'),
(121, '增加后台权限管理', '', '1', '2026-02-26', 0, 5, '2026-02-25 01:06:52', '0000-00-00 00:00:00'),
(122, '产品，家居，运营一篇', '', '1', '2026-02-25', 1, 5, '2026-02-25 01:10:05', '0000-00-00 00:00:00'),
(123, '鹰牌生活数据查询', '', '1', '2026-02-25', 1, 5, '2026-02-25 01:51:39', '0000-00-00 00:00:00'),
(125, '更改关注和朋友的逻辑关系', '', '3', '2026-02-25', 1, 5, '2026-02-25 03:15:30', '2026-02-25 06:09:51');

-- --------------------------------------------------------

--
-- 表的结构 `users`
--

CREATE TABLE IF NOT EXISTS `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `avatar` varchar(255) DEFAULT NULL,
  `bio` text,
  `gender` enum('male','female','other') DEFAULT NULL,
  `location` varchar(100) DEFAULT NULL,
  `occupation` varchar(100) DEFAULT NULL,
  `website` varchar(255) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NOT NULL DEFAULT '0000-00-00 00:00:00',
  `member_level` varchar(20) DEFAULT 'regular' COMMENT '- regular → 普通会员 - gold → 黄金会员 - platinum → 铂金会员 - black → 黑卡会员',
  `email_verified` tinyint(1) DEFAULT '0',
  `verification_token` varchar(255) DEFAULT NULL,
  `reset_token` varchar(255) DEFAULT NULL,
  `token_expires_at` datetime DEFAULT NULL,
  `achievement_points` int(11) NOT NULL DEFAULT '0' COMMENT '成就分',
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`),
  KEY `idx_username` (`username`),
  KEY `idx_email` (`email`)
) ENGINE=MyISAM  DEFAULT CHARSET=utf8 AUTO_INCREMENT=7 ;

--
-- 转存表中的数据 `users`
--

INSERT INTO `users` (`id`, `username`, `email`, `password_hash`, `avatar`, `bio`, `gender`, `location`, `occupation`, `website`, `created_at`, `updated_at`, `member_level`, `email_verified`, `verification_token`, `reset_token`, `token_expires_at`, `achievement_points`) VALUES
(1, 'libo', '1@qq.com', '$2b$12$krNifcHv/kGYQ8R8.dqAOOgmY5O3quib/5DVvEJOVnRdB2dqcm/1y', '/static/uploads/avatars/5193c4db49a04a558287a022f4ff27ac.jpg', NULL, NULL, NULL, NULL, NULL, '2026-02-02 08:15:45', '2026-02-03 04:27:27', 'regular', 0, NULL, NULL, NULL, 15),
(2, 'halibote', '12@qq.com', '$2b$12$kWJ1O6xk4FpH/z/FJoPHg.6yozh9l87WhLAg61sXyl6a3TwDBNmFG', '/static/uploads/avatars/dc2c68e6a57d454583a3b8ab7d836b3d.jpg', NULL, NULL, NULL, NULL, NULL, '2026-02-02 08:16:23', '2026-02-03 04:28:54', 'regular', 0, NULL, NULL, NULL, 3),
(3, 'bobo', '1234@qq.com', '$2b$12$WeJE1SLxoKmZPEH.NK8gAOItUHQTIXtYQrjxGckHS7wryRcF0j6k6', NULL, NULL, NULL, NULL, NULL, NULL, '2026-02-02 08:16:40', '0000-00-00 00:00:00', 'regular', 0, NULL, NULL, NULL, 0),
(4, 'halibox', '123@qq.com', '$2b$12$/ZL0FtN/z.TcziiPcOsxmeqbBlqkRStERZgT9TVvqVFQ3enN5Ss/u', NULL, NULL, NULL, NULL, NULL, NULL, '2026-02-02 08:17:11', '0000-00-00 00:00:00', 'regular', 0, NULL, NULL, NULL, 0),
(5, 'hali', '1472246735@qq.com', '$2b$12$Tt8Bv.HZoUQnrem83GNi.e.HeoyosPWLwJU0I98FpLjEkyHoGKr3q', '/static/uploads/avatars/00172cfc7afe4068976603e8941ac534.jpg', 'PMP项目金牌讲师', 'male', '广东', '软件工程师', NULL, '2026-02-02 08:17:26', '2026-02-07 03:15:59', 'regular', 0, NULL, 'avjm1K428SVnHIuJ8cD1wrUELAJbSqVz', '2026-02-05 06:32:52', 69),
(6, 'halibotey', '1111@qq.com', '$2b$12$mmYXDtKS2S05PF1/hFVWlODl198bSVYN0IvpiL4Nx8L/O3e3vn1Nq', NULL, NULL, NULL, NULL, NULL, NULL, '2026-02-03 09:22:37', '0000-00-00 00:00:00', 'regular', 0, NULL, NULL, NULL, 0);

-- --------------------------------------------------------

--
-- 表的结构 `user_achievements`
--

CREATE TABLE IF NOT EXISTS `user_achievements` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL,
  `action_type` varchar(50) NOT NULL,
  `achievement_name` varchar(100) NOT NULL,
  `description` text,
  `unlocked_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `points` int(11) DEFAULT '0',
  PRIMARY KEY (`id`),
  KEY `fk_user_achievements_user` (`user_id`)
) ENGINE=MyISAM  DEFAULT CHARSET=utf8 AUTO_INCREMENT=26 ;

--
-- 转存表中的数据 `user_achievements`
--

INSERT INTO `user_achievements` (`id`, `user_id`, `action_type`, `achievement_name`, `description`, `unlocked_at`, `points`) VALUES
(1, 5, 'mood_post', '', NULL, '2026-02-04 08:38:14', 3),
(2, 5, 'mood_post', '', NULL, '2026-02-04 08:38:35', 3),
(3, 5, 'task_complete', '', NULL, '2026-02-04 08:51:50', 5),
(4, 1, 'mood_post', '', NULL, '2026-02-04 08:55:25', 3),
(5, 5, 'mood_post', '', NULL, '2026-02-04 09:00:20', 3),
(6, 5, 'task_complete', '', NULL, '2026-02-04 10:08:47', 5),
(7, 5, 'task_complete', '', NULL, '2026-02-05 03:10:50', 5),
(8, 5, 'task_complete', '', NULL, '2026-02-05 03:11:00', 5),
(9, 5, 'task_complete', '', NULL, '2026-02-05 03:11:20', 5),
(10, 5, 'task_complete', '', NULL, '2026-02-05 03:25:15', 5),
(11, 5, 'mood_post', '', NULL, '2026-02-05 03:27:40', 3),
(12, 1, 'mood_post', '', NULL, '2026-02-05 03:28:37', 3),
(13, 1, 'mood_post', '', NULL, '2026-02-05 03:29:17', 3),
(14, 5, 'mood_post', '', NULL, '2026-02-05 03:49:50', 3),
(15, 5, 'mood_post', '', NULL, '2026-02-06 05:44:48', 3),
(16, 5, 'mood_post', '', NULL, '2026-02-06 05:47:45', 3),
(17, 5, 'mood_post', '', NULL, '2026-02-06 06:38:07', 3),
(18, 5, 'mood_post', '', NULL, '2026-02-06 06:40:16', 3),
(19, 5, 'mood_post', '', NULL, '2026-02-07 04:13:45', 3),
(20, 1, 'mood_post', '', NULL, '2026-02-07 05:40:07', 3),
(21, 5, 'mood_post', '', NULL, '2026-02-07 09:51:47', 3),
(22, 5, 'mood_post', '', NULL, '2026-02-25 03:30:59', 3),
(23, 5, 'mood_post', '', NULL, '2026-02-25 03:31:16', 3),
(24, 1, 'mood_post', '', NULL, '2026-02-25 04:10:04', 3),
(25, 2, 'mood_post', '', NULL, '2026-02-25 04:11:24', 3);

-- --------------------------------------------------------

--
-- 表的结构 `user_follows`
--

CREATE TABLE IF NOT EXISTS `user_follows` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL COMMENT '关注者ID',
  `following_id` int(11) NOT NULL COMMENT '被关注者ID',
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '关注时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_following` (`user_id`,`following_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_following_id` (`following_id`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB  DEFAULT CHARSET=utf8mb4 COMMENT='用户关注关系表' AUTO_INCREMENT=7 ;

--
-- 转存表中的数据 `user_follows`
--

INSERT INTO `user_follows` (`id`, `user_id`, `following_id`, `created_at`) VALUES
(1, 2, 5, '2026-02-25 03:51:10'),
(2, 2, 1, '2026-02-25 04:06:52'),
(3, 1, 2, '2026-02-25 04:13:13'),
(6, 5, 1, '2026-02-25 04:40:55');

-- --------------------------------------------------------

--
-- 表的结构 `user_friends`
--

CREATE TABLE IF NOT EXISTS `user_friends` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `friend_id` int(11) NOT NULL,
  `status` enum('pending','accepted','rejected') DEFAULT 'pending',
  `message` varchar(255) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` date NOT NULL DEFAULT '0000-00-00',
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_friend` (`user_id`,`friend_id`),
  KEY `friend_id` (`friend_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8 AUTO_INCREMENT=1 ;

-- --------------------------------------------------------

--
-- 表的结构 `user_friend_groups`
--

CREATE TABLE IF NOT EXISTS `user_friend_groups` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `group_id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_group_member` (`group_id`,`user_id`),
  KEY `idx_group_id` (`group_id`),
  KEY `idx_user_id` (`user_id`)
) ENGINE=MyISAM DEFAULT CHARSET=utf8 AUTO_INCREMENT=1 ;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
