-- 修复 tasks 表的 updated_at 默认值问题
-- 执行此 SQL 脚本以修复数据库表结构

USE task_management;

-- 1. 备份现有数据（可选）
-- CREATE TABLE tasks_backup AS SELECT * FROM tasks;

-- 2. 修改 updated_at 字段，将默认值从 '0000-00-00 00:00:00' 改为 NULL
ALTER TABLE tasks 
MODIFY COLUMN updated_at TIMESTAMP NULL DEFAULT NULL;

-- 3. 更新所有 '0000-00-00 00:00:00' 的值为 created_at 的值
UPDATE tasks 
SET updated_at = created_at 
WHERE updated_at = '0000-00-00 00:00:00';

-- 4. 为 updated_at 添加触发器，自动更新时间
DELIMITER //
CREATE TRIGGER update_tasks_timestamp 
BEFORE UPDATE ON tasks 
FOR EACH ROW 
BEGIN
    SET NEW.updated_at = CURRENT_TIMESTAMP;
END//
DELIMITER ;

-- 5. 验证修改
-- SELECT * FROM tasks LIMIT 10;
