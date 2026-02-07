CREATE TABLE IF NOT EXISTS `employee` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `name` VARCHAR(255) NOT NULL COMMENT '员工姓名',
  `email` VARCHAR(255) NOT NULL UNIQUE COMMENT '员工邮箱',
  `phone` VARCHAR(20) COMMENT '员工电话',
  `department` VARCHAR(100) COMMENT '部门',
  `position` VARCHAR(100) COMMENT '职位',
  `status` VARCHAR(50) DEFAULT 'active' COMMENT '状态: active/inactive',
  `hire_date` DATE COMMENT '入职日期',
  `salary` DECIMAL(10, 2) COMMENT '薪资',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_status` (`status`),
  INDEX `idx_department` (`department`),
  INDEX `idx_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='员工信息表';
