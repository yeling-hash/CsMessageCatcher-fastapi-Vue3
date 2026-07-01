-- ============================================================
-- CsMessageCatcher 数据库初始化脚本
-- 数据库: SQLite (skins.db)
-- 使用时直接: sqlite3 skins.db < init.sql
-- ============================================================

-- 国内平台饰品价格表
CREATE TABLE IF NOT EXISTS domestic_skins (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        VARCHAR(256) NOT NULL,          -- 饰品名称
    wear        VARCHAR(2)   NOT NULL,           -- 磨损度: FN/MW/FT/WW/BS
    c5_price    REAL,                            -- C5GAME 价格
    buff_price  REAL,                            -- Buff 价格
    uu_price    REAL,                            -- UUYP 价格
    price_high  REAL,                            -- 国内三平台最高价
    price_low   REAL                             -- 国内三平台最低价
);

-- 国外平台饰品价格表
CREATE TABLE IF NOT EXISTS foreign_skins (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    VARCHAR(256) NOT NULL,              -- 饰品名称
    wear    VARCHAR(2)   NOT NULL,               -- 磨损度: FN/MW/FT/WW/BS
    price   REAL                                 -- CSFloat 价格
);

-- 联合索引: 按名称+磨损快速匹配
CREATE INDEX IF NOT EXISTS idx_domestic_name_wear ON domestic_skins(name, wear);
CREATE INDEX IF NOT EXISTS idx_foreign_name_wear  ON foreign_skins(name, wear);
