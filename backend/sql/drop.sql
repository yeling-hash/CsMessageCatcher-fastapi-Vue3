-- ============================================================
-- CsMessageCatcher 数据库重置脚本（清空所有数据, 保留表结构）
-- 使用时: sqlite3 skins.db < drop.sql
-- ============================================================

DELETE FROM domestic_skins;
DELETE FROM foreign_skins;
