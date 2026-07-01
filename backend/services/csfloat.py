"""CSFloat API 客户端 —— 获取国外平台饰品价格（单位: 美元分 → 转为美元）"""

import httpx
from config import settings

# CSFloat 价格列表接口 —— 返回全量市价（缓存约 2 小时）
PRICE_LIST_URL = f"{settings.csfloat_base_url}/listings/price-list"


async def fetch_price_list() -> dict[str, float]:
    """
    从 CSFloat 拉取全量价格清单。

    返回格式（预估）:
        [
            {
                "market_hash_name": "AK-47 | Redline (Field-Tested)",
                "price": 1250,       # 单位: 美分
                ...
            },
            ...
        ]

    返回值:
        {"AK-47 | Redline (Field-Tested)": 12.50, ...}   # 已转为美元
    """
    if not settings.csfloat_api_key:
        return {}

    headers = {
        "Authorization": f"Bearer {settings.csfloat_api_key}",
        "Accept": "application/json",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(PRICE_LIST_URL, headers=headers)
        resp.raise_for_status()
        raw = resp.json()

    # CSFloat 可能直接返回数组, 也可能包在 {data: [...]} 里
    items = raw if isinstance(raw, list) else raw.get("data", raw.get("items", []))

    result: dict[str, float] = {}
    for item in items:
        name = item.get("market_hash_name", "")
        price = item.get("price", item.get("lowest_price", 0))
        if name and price:
            # CSFloat 价格单位是美分, 转为美元
            result[name] = float(price) / 100.0

    return result


async def fetch_prices_batch(market_hash_names: list[str]) -> dict[str, float | None]:
    """
    批量获取指定饰品的 CSFloat 价格。

    先拉全量价格清单, 再按需筛选 —— CSFloat 没有按名批量查询的接口。

    返回: {"AK-47 | Redline (Field-Tested)": 12.50, "M4A1-S | ...": None, ...}
    """
    all_prices = await fetch_price_list()

    result: dict[str, float | None] = {}
    for name in market_hash_names:
        result[name] = all_prices.get(name)

    return result
