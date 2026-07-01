# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

CS:GO/CS2 skin price arbitrage tool. Compares skin prices across Chinese platforms (C5GAME, Buff, UUYP) and the international platform CSFloat, computing profit-margin percentages for two ranked leaderboards (top 30 each).

## Tech Stack

- **Backend:** Python / FastAPI (async) + SQLAlchemy 2.0 (async) + SQLite
- **Frontend:** Vue 3 (composition API, `<script setup>`) + Vite + Axios
- **Data Sources:**
  - SteamDT API — 国内三平台价格 (C5/Buff/UU, 人民币)
  - CSFloat API — 国外平台价格 (CSFloat, 美元 → 自动转人民币)

## Commands

```bash
# 后端 —— 开发启动
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8080

# 后端 —— 安装依赖（需要先激活 .venv）
.venv\Scripts\activate && pip install -r backend/requirements.txt

# 数据库 —— SQL 脚本初始化
cd backend
sqlite3 skins.db < sql/init.sql       # 建表 + 建索引
sqlite3 skins.db < sql/drop.sql       # 清空数据（保留表结构）

# 前端 —— 开发启动（Vite 代理 /api → 127.0.0.1:8080）
cd frontend
npm run dev

# 前端 —— 生产构建
cd frontend
npm run build
```

## API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/health` | 健康检查（含汇率、同步间隔） |
| GET | `/api/domestic-high?limit=30` | 国内高价→国外低价 套利排行榜 |
| GET | `/api/foreign-high?limit=30` | 国外高价→国内低价 套利排行榜 |
| POST | `/api/sync` | 双源同步: SteamDT(国内) + CSFloat(国外) 写入数据库 |

## Architecture

```
├── backend/
│   ├── main.py              # FastAPI 入口, lifespan: 建表 + 首次同步 + 后台定时任务
│   ├── config.py             # 配置: API Key, 汇率, 手续费率, 自动同步间隔
│   ├── database.py           # SQLAlchemy async engine + init_db() + init_db_from_sql()
│   ├── models.py             # DomesticSkin / ForeignSkin / Wear enum
│   ├── schemas.py            # Pydantic 请求/响应模型
│   ├── skins.txt             # 默认饰品列表（50 条热门饰品）
│   ├── sql/
│   │   ├── init.sql          # 建表 + 索引（纯 SQL）
│   │   └── drop.sql          # 清空数据
│   ├── services/
│   │   ├── steamdt.py        # SteamDT 国内价格客户端（¥）
│   │   └── csfloat.py        # CSFloat 国外价格客户端（$ → ¥）
│   └── routers/
│       ├── arbitrage.py      # 两个排行榜: JOIN + 利润率计算
│       └── data_sync.py      # 双源同步: SteamDT(国内) + CSFloat(国外) 写入数据库
├── frontend/
│   ├── vite.config.js        # Vite 配置, devServer proxy /api → 8080
│   └── src/
│       ├── main.js
│       ├── App.vue           # 根组件: 刷新按钮触发双源同步 → 拉取排行
│       ├── api/index.js      # Axios 封装
│       └── components/
│           ├── NavBar.vue    # 顶栏
│           └── LeaderboardTable.vue  # 排行表格（磨损颜色标签）
└── CLAUDE.md
```

### Data Flow

1. 启动时 `main.py` lifespan 自动执行首次同步 + 启动后台定时任务
2. `data_sync.py` 双源拉取: SteamDT → `domestic_skins`(C5/Buff/UU, ¥) + CSFloat → `foreign_skins`(USD→CNY, 扣手续费)
3. 前端点「刷新」→ `POST /api/sync` → `GET /api/domestic-high` + `GET /api/foreign-high`
4. `arbitrage.py` JOIN 两张表计算利润率%, 降序取 top 30

### Key Design Decisions

- **双数据源**: SteamDT（国内, ¥）+ CSFloat（国外, $→¥）。SteamDT 不返回 CSFloat 数据, 所以国外价格单独从 CSFloat API 拉取。
- **汇率处理**: CSFloat 价格（美分→美元→人民币）, 汇率在 `config.py` / `.env` 配置（`USD_TO_CNY`）。
- **手续费计入**: 同步时国外价格已扣除 CSFloat 手续费（2.5%）, 国内价格原始保留。实际交易时需额外考虑国内平台手续费（2%）。
- **后台自动同步**: `main.py` lifespan 启动 asyncio 定时任务, 间隔由 `AUTO_SYNC_INTERVAL_MINUTES` 控制（默认 10 分钟）。设为 0 关闭。
- **SQLite**（无 Redis）—— 用户量少, 单机 SQLite 足够；async 驱动用 `aiosqlite`。
- **Upsert 策略**: 同步时按 `(name, wear)` 查重, 存在更新, 不存在插入。
- **环境变量**: 全部配置通过 `backend/.env` 注入, 由 `pydantic-settings` 加载。模板见 `backend/.env.example`。
