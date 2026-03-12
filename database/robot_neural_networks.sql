-- 机器人神经网络模型存储表
-- 用于存储训练好的神经网络模型

CREATE TABLE IF NOT EXISTS `robot_neural_networks` (
  `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `model_name` VARCHAR(100) NOT NULL COMMENT '模型名称',
  `robot_id` INT(11) DEFAULT NULL COMMENT '机器人ID（NULL表示通用模型）',
  `model` LONGTEXT NOT NULL COMMENT '序列化的模型数据',
  `scaler` LONGTEXT DEFAULT NULL COMMENT '序列化的标准化器数据',
  `training_samples` INT(11) DEFAULT 0 COMMENT '训练样本数',
  `accuracy` DECIMAL(5,4) DEFAULT NULL COMMENT '模型准确率',
  `model_version` VARCHAR(20) DEFAULT '1.0' COMMENT '模型版本',
  `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否启用',
  `created_at` DATETIME NOT NULL COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT NULL COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_model_robot` (`model_name`, `robot_id`),
  KEY `idx_model_name` (`model_name`),
  KEY `idx_robot_id` (`robot_id`),
  KEY `idx_is_active` (`is_active`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机器人神经网络模型表';

-- 机器人神经网络训练记录表
CREATE TABLE IF NOT EXISTS `robot_nn_training_history` (
  `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `robot_id` INT(11) DEFAULT NULL COMMENT '机器人ID',
  `model_name` VARCHAR(100) NOT NULL COMMENT '模型名称',
  `training_samples` INT(11) NOT NULL COMMENT '训练样本数',
  `test_samples` INT(11) NOT NULL COMMENT '测试样本数',
  `accuracy` DECIMAL(5,4) DEFAULT NULL COMMENT '准确率',
  `loss` DECIMAL(10,6) DEFAULT NULL COMMENT '损失值',
  `training_time` INT(11) DEFAULT NULL COMMENT '训练时长（秒）',
  `hyperparameters` TEXT DEFAULT NULL COMMENT '超参数配置（JSON）',
  `status` VARCHAR(20) DEFAULT 'completed' COMMENT '状态：running, completed, failed',
  `error_message` TEXT DEFAULT NULL COMMENT '错误信息',
  `created_at` DATETIME NOT NULL COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_robot_id` (`robot_id`),
  KEY `idx_model_name` (`model_name`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机器人神经网络训练记录表';

-- 机器人神经网络预测记录表
CREATE TABLE IF NOT EXISTS `robot_nn_predictions` (
  `id` INT(11) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `robot_id` INT(11) NOT NULL COMMENT '机器人ID',
  `model_name` VARCHAR(100) NOT NULL COMMENT '模型名称',
  `input_features` TEXT DEFAULT NULL COMMENT '输入特征（JSON）',
  `prediction` TEXT NOT NULL COMMENT '预测结果（JSON）',
  `confidence` DECIMAL(5,4) DEFAULT NULL COMMENT '置信度',
  `actual_outcome` TEXT DEFAULT NULL COMMENT '实际结果（用于验证）',
  `is_correct` TINYINT(1) DEFAULT NULL COMMENT '预测是否正确',
  `source` VARCHAR(20) DEFAULT 'neural_network' COMMENT '来源：neural_network/rule_based/heuristic',
  `created_at` DATETIME NOT NULL COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_robot_id` (`robot_id`),
  KEY `idx_model_name` (`model_name`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='机器人神经网络预测记录表';
