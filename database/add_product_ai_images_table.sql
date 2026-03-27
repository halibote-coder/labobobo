-- 创建AI生成的独立图片表
CREATE TABLE IF NOT EXISTS `product_ai_images` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `product_image_id` INT NOT NULL COMMENT '产品图片ID',
  `language_code` VARCHAR(10) NOT NULL COMMENT '语言代码',
  `detail_type` VARCHAR(50) NOT NULL COMMENT '详情图类型 white_bg, kitchen, closeup, usage, exploded, comparison',
  `image_path` VARCHAR(500) COMMENT '图片路径',
  `image_url` VARCHAR(500) COMMENT '图片URL',
  `prompt` TEXT COMMENT '生成提示词',
  `width` INT COMMENT '图片宽度',
  `height` INT COMMENT '图片高度',
  `file_size` INT COMMENT '文件大小（字节）',
  `sort_order` INT DEFAULT 0 COMMENT '排序顺序',
  `status` TINYINT DEFAULT 0 COMMENT '状态 0-生成中 1-已完成 2-失败',
  `error_message` TEXT COMMENT '错误信息',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  INDEX `idx_product_image_id` (`product_image_id`),
  INDEX `idx_language_code` (`language_code`),
  INDEX `idx_detail_type` (`detail_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='产品AI生成图片表';
