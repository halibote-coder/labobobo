-- 修改robot_memory表的memory_type字段，扩大字段长度以支持更长的memory_type值

ALTER TABLE robot_memory MODIFY COLUMN memory_type VARCHAR(50) DEFAULT NULL COMMENT '记忆类型';


robot_users_config 的 status 字段定义为 enum('active','inactive') ，但代码中 robot_users_services.py:1127 将暂停状态设为 'paused' ，该值不在 ENUM 允许值中，导致 MySQL 报错数据截断。

解决方案： 已修改数据库表结构，将 status 字段更新为 enum('active','paused','inactive') ，现在支持三种状态：