"""数据同步路由 —— SteamDT（国内）+ CSFloat（国外）双源拉取价格入库"""

import time
from pathlib import Path

from fastapi import APIRouter, Depends, Body
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database import get_db
from models import DomesticSkin, ForeignSkin, Wear
from services.steamdt import fetch_prices as fetch_domestic
from services.csfloat import fetch_prices_batch as fetch_foreign

router = APIRouter(prefix="/api", tags=["data-sync"])

DEFAULT_SKINS_FILE = Path(__file__).resolve().parent.parent / "skins.txt"
USD_TO_CNY = settings.usd_to_cny
FEE_DOMESTIC = settings.fee_domestic
FEE_FOREIGN = settings.fee_foreign


def _load_default_skins() -> list[str]:
    if not DEFAULT_SKINS_FILE.exists():
        return []
    lines = DEFAULT_SKINS_FILE.read_text(encoding="utf-8").strip().splitlines()
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")]


# ─── 公开函数，供 main.py 自动同步调用 ──────────────────────

async def sync_domestic(names: list[str], db: AsyncSession) -> tuple[int, int]:
    """
    从 SteamDT 拉取国内价格 + Steam 市场价格, 写入两张表, 返回 (国内条数, 国外条数)。

    - domestic_skins: C5/BUFF/YOUPIN 的 sellPrice → price_high/price_low
    - foreign_skins: STEAM 平台 sellPrice 作为国外基准（国区 ¥, 无需汇率转换）
    """
    data = await fetch_domestic(names)
    if not data.get("success"):
        return 0, 0

    dom_count = 0
    for_count = 0

    for raw_name, platforms in data.get("data", {}).items():
        if not platforms:
            continue

        wear = _parse_wear(raw_name)
        name = _strip_wear(raw_name, wear)

        # ── 国内价格: C5 / BUFF / YOUPIN ──
        c5 = _get_sell_price(platforms, "C5")
        buff = _get_sell_price(platforms, "BUFF")
        youpin = _get_sell_price(platforms, "YOUPIN")

        prices = [p for p in [c5, buff, youpin] if p is not None]
        price_high = max(prices) if prices else None
        price_low = min(prices) if prices else None

        row = (await db.execute(
            select(DomesticSkin).where(DomesticSkin.name == name, DomesticSkin.wear == wear)
        )).scalar()
        if row:
            row.c5_price = c5
            row.buff_price = buff
            row.uu_price = youpin
            row.price_high = price_high
            row.price_low = price_low
        else:
            db.add(DomesticSkin(
                name=name, wear=wear,
                c5_price=c5, buff_price=buff, uu_price=youpin,
                price_high=price_high, price_low=price_low,
            ))
        dom_count += 1

        # ── 国外价格: STEAM 市场（国区 ¥, 扣除 Steam 15% 手续费作为净价基准）──
        steam_price = _get_sell_price(platforms, "STEAM")
        if steam_price and steam_price > 0:
            # Steam 市场价含 15% 手续费, 净价 ≈ sellPrice / 1.15
            steam_net = round(steam_price / 1.15, 2)
            for_row = (await db.execute(
                select(ForeignSkin).where(ForeignSkin.name == name, ForeignSkin.wear == wear)
            )).scalar()
            if for_row:
                for_row.price = steam_net
            else:
                db.add(ForeignSkin(name=name, wear=wear, price=steam_net))
            for_count += 1

    return dom_count, for_count


async def sync_foreign(names: list[str], db: AsyncSession) -> int:
    """从 CSFloat 拉取国外价格, USD→CNY 后写入 foreign_skins, 返回同步条数"""
    if not settings.csfloat_api_key or "your_csfloat" in settings.csfloat_api_key:
        return 0

    prices_map = await fetch_foreign(names)
    synced = 0

    for raw_name, price_usd in prices_map.items():
        if price_usd is None:
            continue
        wear = _parse_wear(raw_name)
        name = _strip_wear(raw_name, wear)
        price_cny = round(price_usd * USD_TO_CNY * (1 - FEE_FOREIGN), 2)

        row = (await db.execute(
            select(ForeignSkin).where(ForeignSkin.name == name, ForeignSkin.wear == wear)
        )).scalar()
        if row:
            row.price = price_cny
        else:
            db.add(ForeignSkin(name=name, wear=wear, price=price_cny))
        synced += 1

    return synced


# ─── API 路由 ────────────────────────────────────────────

_last_sync_time = 0.0  # 用于 batch 接口限速 (1次/分钟)


@router.post("/sync")
async def sync_prices(
    market_hash_names: list[str] = Body(default_factory=_load_default_skins),
    db: AsyncSession = Depends(get_db),
):
    """
    双源同步: SteamDT(国内 C5/Buff/UU) + CSFloat(国外, $→¥)。
    body 为空时自动从 skins.txt 加载列表。
    """
    global _last_sync_time

    if not market_hash_names:
        return {"ok": False, "msg": "market_hash_names 不能为空，请在 skins.txt 中添加饰品"}

    # SteamDT batch 接口限速 1次/分钟
    elapsed = time.time() - _last_sync_time
    if elapsed < 60:
        wait = 60 - elapsed
        return {
            "ok": False,
            "msg": f"SteamDT batch 接口限速 (1次/分钟), 请 {wait:.0f} 秒后重试",
            "retry_after": int(wait),
        }

    _last_sync_time = time.time()

    dom_count, steam_count = await sync_domestic(market_hash_names, db)
    for_count = steam_count  # Steam 市场价作为国外基准
    csfloat_count = await sync_foreign(market_hash_names, db)
    if csfloat_count > 0:
        for_count = csfloat_count  # CSFloat 优先级更高
    await db.commit()

    return {
        "ok": True,
        "domestic_synced": dom_count,
        "foreign_synced": for_count,
        "total": len(market_hash_names),
        "exchange_rate": USD_TO_CNY,
        "fee_domestic_pct": round(FEE_DOMESTIC * 100, 1),
        "fee_foreign_pct": round(FEE_FOREIGN * 100, 1),
    }


def _get_sell_price(platforms: dict, platform: str) -> float | None:
    """从新格式平台数据中提取 sellPrice"""
    p = platforms.get(platform)
    if p and isinstance(p, dict):
        val = p.get("sellPrice", 0)
        return float(val) if val else None
    return None


WEAR_MAP = {
    "Factory New": Wear.FN, "Minimal Wear": Wear.MW,
    "Field-Tested": Wear.FT, "Well-Worn": Wear.WW, "Battle-Scarred": Wear.BS,
    "崭新出厂": Wear.FN, "略有磨损": Wear.MW,
    "久经沙场": Wear.FT, "破损不堪": Wear.WW, "战痕累累": Wear.BS,
}


def _parse_wear(raw_name: str) -> Wear:
    for label, wear_enum in WEAR_MAP.items():
        if label in raw_name:
            return wear_enum
    return Wear.FT


def _strip_wear(raw_name: str, wear: Wear) -> str:
    for label in WEAR_MAP:
        if label in raw_name:
            return raw_name.replace(f" ({label})", "").replace(f"（{label}）", "")
    return raw_name
