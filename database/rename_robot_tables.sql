-- 重命名行业专家相关表
-- 兼容MySQL 5.5版本

-- 重命名 expert_analysis 表为 robot_expert_analysis
RENAME TABLE expert_analysis TO robot_expert_analysis;

-- 重命名 industry_categories 表为 robot_industry_categories
RENAME TABLE industry_categories TO robot_industry_categories;

-- 重命名 industry_news 表为 robot_industry_news
RENAME TABLE industry_news TO robot_industry_news;
