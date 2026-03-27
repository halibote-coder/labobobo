CREATE TABLE IF NOT EXISTS `product_images` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `user_id` INT NOT NULL COMMENT '用户ID',
  `product_name` VARCHAR(255) NOT NULL COMMENT '产品名称',
  `front_image` VARCHAR(500) COMMENT '正面图路径',
  `side_image` VARCHAR(500) COMMENT '侧面图路径',
  `top_image` VARCHAR(500) COMMENT '俯视图路径',
  `selling_points` TEXT COMMENT '产品卖点',
  `language` VARCHAR(10) DEFAULT 'zh-CN' COMMENT '目标语言',
  `model` VARCHAR(50) DEFAULT 'nano-banana' COMMENT 'AI模型',
  `size` VARCHAR(20) DEFAULT '1024x1024' COMMENT '尺寸比例',
  `quality` VARCHAR(20) DEFAULT 'standard' COMMENT '清晰度',
  `count` INT DEFAULT 1 COMMENT '生成数量',
  `style` VARCHAR(20) DEFAULT 'vivid' COMMENT '图片风格',
  `detail_type` VARCHAR(50) DEFAULT 'white_bg' COMMENT '详情图类型 white_bg, kitchen, closeup, usage, exploded, comparison',
  `status` TINYINT DEFAULT 0 COMMENT '状态 0-待处理 1-处理中 2-已完成 3-失败',
  `error_message` TEXT COMMENT '错误信息',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` TIMESTAMP DEFAULT '0000-00-00 00:00:00' COMMENT '更新时间',
  INDEX `idx_user_id` (`user_id`),
  INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='产品图片表';

CREATE TABLE IF NOT EXISTS `product_long_images` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `product_image_id` INT NOT NULL COMMENT '产品图片ID',
  `language_code` VARCHAR(10) NOT NULL COMMENT '语言代码 zh-CN, en-US, ja-JP等',
  `image_path` VARCHAR(500) COMMENT '长图路径',
  `image_url` VARCHAR(500) COMMENT '长图URL',
  `width` INT COMMENT '图片宽度',
  `height` INT COMMENT '图片高度',
  `file_size` INT COMMENT '文件大小（字节）',
  `status` TINYINT DEFAULT 0 COMMENT '状态 0-生成中 1-已完成 2-失败',
  `error_message` TEXT COMMENT '错误信息',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` TIMESTAMP DEFAULT '0000-00-00 00:00:00' COMMENT '更新时间',
  INDEX `idx_product_image_id` (`product_image_id`),
  INDEX `idx_language_code` (`language_code`),
  INDEX `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='产品长图表';

CREATE TABLE IF NOT EXISTS `product_translations` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `product_image_id` INT NOT NULL COMMENT '产品图片ID',
  `language_code` VARCHAR(10) NOT NULL COMMENT '语言代码',
  `field_name` VARCHAR(50) NOT NULL COMMENT '字段名称 product_name, selling_points等',
  `original_text` TEXT COMMENT '原始文本',
  `translated_text` TEXT COMMENT '翻译文本',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  INDEX `idx_product_image_id` (`product_image_id`),
  INDEX `idx_language_code` (`language_code`),
  INDEX `idx_field_name` (`field_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='产品翻译表';

CREATE TABLE IF NOT EXISTS `ai_generation_tasks` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `product_image_id` INT NOT NULL COMMENT '产品图片ID',
  `task_type` VARCHAR(50) NOT NULL COMMENT '任务类型 image_generation, translation等',
  `task_status` TINYINT DEFAULT 0 COMMENT '任务状态 0-待处理 1-处理中 2-已完成 3-失败',
  `request_data` TEXT COMMENT '请求数据JSON',
  `response_data` TEXT COMMENT '响应数据JSON',
  `error_message` TEXT COMMENT '错误信息',
  `started_at` TIMESTAMP DEFAULT '0000-00-00 00:00:00' COMMENT '开始时间',
  `completed_at` TIMESTAMP DEFAULT '0000-00-00 00:00:00' COMMENT '完成时间',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  INDEX `idx_product_image_id` (`product_image_id`),
  INDEX `idx_task_type` (`task_type`),
  INDEX `idx_task_status` (`task_status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='AI生成任务表';

DELIMITER $$

CREATE TRIGGER `product_images_update_timestamp` BEFORE UPDATE ON `product_images`
FOR EACH ROW
BEGIN
  SET NEW.updated_at = NOW();
END$$

CREATE TRIGGER `product_long_images_update_timestamp` BEFORE UPDATE ON `product_long_images`
FOR EACH ROW
BEGIN
  SET NEW.updated_at = NOW();
END$$

DELIMITER ;
