"""套利排行榜路由 —— 国内高价 / 国外高价"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, case
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from database import get_db
from models import DomesticSkin, ForeignSkin
from schemas import ArbitrageItem, LeaderboardResponse

router = APIRouter(prefix="/api", tags=["arbitrage"])


@router.get("/domestic-high", response_model=LeaderboardResponse)
async def domestic_high(
    limit: int = Query(default=30, le=100),
    db: AsyncSession = Depends(get_db),
):
    """
    国内高价服务：
    (国内最高价 - 国外价格) / 国外价格 × 100%，降序取前 N 条。

    SQL 逻辑:
        SELECT d.*, f.price,
               (d.price_high - f.price) / f.price * 100 AS profit_pct
        FROM domestic_skins d
        JOIN foreign_skins f ON d.name = f.name AND d.wear = f.wear
        WHERE f.price > 0
        ORDER BY profit_pct DESC
        LIMIT :limit
    """
    d = aliased(DomesticSkin)
    f = aliased(ForeignSkin)

    profit_expr = ((d.price_high - f.price) / f.price * 100).label("profit_pct")

    stmt = (
        select(
            d.id,
            d.name,
            d.wear,
            d.price_high.label("domestic_high"),
            d.price_low.label("domestic_low"),
            f.price.label("foreign_price"),
            profit_expr,
        )
        .select_from(d)
        .join(f, (d.name == f.name) & (d.wear == f.wear))
        .where(f.price > 0, d.price_high.isnot(None))
        .order_by(profit_expr.desc())
        .limit(limit)
    )

    result = await db.execute(stmt)
    rows = result.all()

    items = [
        ArbitrageItem(
            id=row.id,
            name=row.name,
            wear=row.wear.value if hasattr(row.wear, "value") else row.wear,
            domestic_high=row.domestic_high,
            domestic_low=row.domestic_low,
            foreign_price=row.foreign_price,
            profit_pct=round(row.profit_pct, 2),
        )
        for row in rows
    ]

    return LeaderboardResponse(
        title="国内高价 → 国外低价 套利榜",
        description="(国内最高价 - 国外价格) / 国外价格 × 100%，从高到低排列",
        items=items,
        updated_at=datetime.now(timezone.utc).isoformat(),
    )


@router.get("/foreign-high", response_model=LeaderboardResponse)
async def foreign_high(
    limit: int = Query(default=30, le=100),
    db: AsyncSession = Depends(get_db),
):
    """
    国外高价服务：
    (国外价格 - 国内最低价) / 国内最低价 × 100%，降序取前 N 条。

    SQL 逻辑:
        SELECT d.*, f.price,
               (f.price - d.price_low) / d.price_low * 100 AS profit_pct
        FROM domestic_skins d
        JOIN foreign_skins f ON d.name = f.name AND d.wear = f.wear
        WHERE d.price_low > 0
        ORDER BY profit_pct DESC
        LIMIT :limit
    """
    d = aliased(DomesticSkin)
    f = aliased(ForeignSkin)

    profit_expr = ((f.price - d.price_low) / d.price_low * 100).label("profit_pct")

    stmt = (
        select(
            d.id,
            d.name,
            d.wear,
            d.price_high.label("domestic_high"),
            d.price_low.label("domestic_low"),
            f.price.label("foreign_price"),
            profit_expr,
        )
        .select_from(d)
        .join(f, (d.name == f.name) & (d.wear == f.wear))
        .where(d.price_low > 0, f.price.isnot(None))
        .order_by(profit_expr.desc())
        .limit(limit)
    )

    result = await db.execute(stmt)
    rows = result.all()

    items = [
        ArbitrageItem(
            id=row.id,
            name=row.name,
            wear=row.wear.value if hasattr(row.wear, "value") else row.wear,
            domestic_high=row.domestic_high,
            domestic_low=row.domestic_low,
            foreign_price=row.foreign_price,
            profit_pct=round(row.profit_pct, 2),
        )
        for row in rows
    ]

    return LeaderboardResponse(
        title="国外高价 → 国内低价 套利榜",
        description="(国外价格 - 国内最低价) / 国内最低价 × 100%，从高到低排列",
        items=items,
        updated_at=datetime.now(timezone.utc).isoformat(),
    )
