-- 更新机器人用户配置表，添加人格相关字段

-- 添加说话风格字段
ALTER TABLE `robot_users_config` ADD COLUMN `speaking_style` VARCHAR(50) DEFAULT 'casual' COMMENT '说话风格';

-- 添加情绪状态字段
ALTER TABLE `robot_users_config` ADD COLUMN `emotional_state` VARCHAR(50) DEFAULT 'neutral' COMMENT '当前情绪状态';

-- 添加人格特质字段
ALTER TABLE `robot_users_config` ADD COLUMN `personality_traits` TEXT COMMENT '人格特质（JSON格式）';

-- 添加兴趣爱好字段
ALTER TABLE `robot_users_config` ADD COLUMN `interests` TEXT COMMENT '兴趣爱好（JSON格式）';