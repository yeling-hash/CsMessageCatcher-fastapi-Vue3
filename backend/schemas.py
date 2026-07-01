"""Pydantic 请求 / 响应模型"""

from pydantic import BaseModel


# ── 请求 ──────────────────────────────────────────

class FetchRequest(BaseModel):
    """批量抓取价格请求 —— 传入一组饰品名称和磨损度"""
    items: list["FetchItem"]


class FetchItem(BaseModel):
    market_hash_name: str  # e.g. "AK-47 | Redline (Field-Tested)"


# ── 响应 ──────────────────────────────────────────

class ArbitrageItem(BaseModel):
    """排行榜单条记录"""
    id: int
    name: str
    wear: str
    domestic_high: float | None   # 国内高价
    domestic_low: float | None    # 国内低价
    foreign_price: float | None   # 国外价格（CSFloat）
    profit_pct: float             # 利润率百分比

    model_config = {"from_attributes": True}


class LeaderboardResponse(BaseModel):
    """排行榜返回"""
    title: str
    description: str
    items: list[ArbitrageItem]
    updated_at: str
