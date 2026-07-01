"""CsMessageCatcher —— CS 饰品国内外差价套利工具（FastAPI 后端入口）"""

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from database import init_db, async_session
from routers import arbitrage, data_sync

SKINS_FILE = Path(__file__).resolve().parent / "skins.txt"


def _load_skins() -> list[str]:
    if not SKINS_FILE.exists():
        return []
    lines = SKINS_FILE.read_text(encoding="utf-8").strip().splitlines()
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")]


async def _run_sync_cycle():
    """单次同步: SteamDT 国内 + CSFloat 国外"""
    names = _load_skins()
    if not names:
        print("[auto-sync] skins.txt 为空, 跳过")
        return

    print(f"[auto-sync] 开始同步 {len(names)} 条饰品...")
    async with async_session() as db:
        dom_count, steam_count = await data_sync.sync_domestic(names, db)
        for_count = steam_count
        csfloat_count = await data_sync.sync_foreign(names, db)
        if csfloat_count > 0:
            for_count = csfloat_count
        await db.commit()
    print(f"[auto-sync] 完成: 国内 {dom_count} 条, 国外 {for_count} 条")


async def _auto_sync_loop(interval_minutes: int):
    """后台定时同步循环"""
    while True:
        await asyncio.sleep(interval_minutes * 60)
        try:
            await _run_sync_cycle()
        except Exception as e:
            print(f"[auto-sync] 失败: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时初始化数据库 + 首次同步 + 后台定时"""
    await init_db()

    # 首次同步
    try:
        await _run_sync_cycle()
    except Exception as e:
        print(f"[startup] 首次同步失败: {e}")

    # 后台定时同步 (batch 接口限速 1次/分钟, 间隔不要低于 1 分钟)
    interval = max(settings.auto_sync_interval_minutes, 1)
    task = asyncio.create_task(_auto_sync_loop(interval))
    print(f"[startup] 自动同步已启动, 间隔 {interval} 分钟")

    yield

    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass


app = FastAPI(
    title="CsMessageCatcher",
    description="CS 饰品国内外差价套利排行",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(arbitrage.router)
app.include_router(data_sync.router)


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "exchange_rate": settings.usd_to_cny,
        "auto_sync_minutes": max(settings.auto_sync_interval_minutes, 1),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=True)
