-- 删除无用的数据库表
-- 1. 删除已在模型中移除但数据库可能仍存在的搜索历史表
DROP TABLE IF EXISTS notification_searchhistory;

-- 检查是否还有其他可能的无用表
-- 这里可以添加其他需要删除的表