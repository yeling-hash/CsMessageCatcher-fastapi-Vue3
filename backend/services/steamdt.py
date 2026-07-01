"""SteamDT API 客户端 —— 批量查询饰品在各平台的价格"""

import httpx
from config import settings

# 正确端点: open.steamdt.com (不是 api.steamdt.com!)
BATCH_URL = f"{settings.steamdt_base_url}/open/cs2/v1/price/batch"
# 速率: 每分钟 1 次 batch 请求

# 我们关心的国内三平台
DOMESTIC_PLATFORMS = {"C5", "BUFF", "YOUPIN"}


async def fetch_prices(market_hash_names: list[str]) -> dict:
    """
    调用 SteamDT 批量价格接口。

    请求:
        POST https://open.steamdt.com/open/cs2/v1/price/batch
        Authorization: Bearer {API_KEY}
        Body: {"marketHashNames": ["AK-47 | Redline (Field-Tested)", ...]}

    返回（本函数标准化后）:
        {
            "success": True,
            "data": {
                "AK-47 | Redline (Field-Tested)": {
                    "C5": {"sellPrice": 214.12, "biddingPrice": 200.0},
                    "BUFF": {"sellPrice": 210.5, "biddingPrice": 205.0},
                    "YOUPIN": {"sellPrice": 208.3, "biddingPrice": 407.0},
                }
            }
        }
    """
    if not settings.steamdt_api_key:
        return {"success": False, "errorMsg": "未配置 STEAMDT_API_KEY", "data": {}}

    headers = {
        "Authorization": f"Bearer {settings.steamdt_api_key}",
        "Content-Type": "application/json",
    }
    body = {"marketHashNames": market_hash_names}

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(BATCH_URL, json=body, headers=headers)
            print(f"[SteamDT] {BATCH_URL} -> HTTP {resp.status_code} ({len(resp.text)} bytes)")
            resp.raise_for_status()
            raw = resp.json()
    except httpx.HTTPStatusError as e:
        print(f"[SteamDT] HTTP 错误: {e.response.status_code}")
        return {"success": False, "errorMsg": f"HTTP {e.response.status_code}", "data": {}}
    except Exception as e:
        print(f"[SteamDT] 请求异常: {e}")
        return {"success": False, "errorMsg": str(e), "data": {}}

    if not raw.get("success"):
        msg = raw.get("errorMsg", "未知错误")
        # 限速提示友好化
        if "上限" in msg or "limit" in msg.lower():
            msg = f"[限速] {msg} (batch 接口 1次/分钟, 请等待后重试)"
        return {
            "success": False,
            "errorMsg": msg,
            "errorCode": raw.get("errorCode"),
            "data": {},
        }

    # 标准化: 把数组结构转为 { name: { platform: {sellPrice, biddingPrice} } }
    normalized: dict = {}
    for item in raw.get("data", []):
        name = item.get("marketHashName", "")
        platforms: dict = {}
        for p in item.get("dataList", []):
            plat_name = p.get("platform", "")
            platforms[plat_name] = {
                "sellPrice": p.get("sellPrice", 0),
                "biddingPrice": p.get("biddingPrice", 0),
                "sellCount": p.get("sellCount", 0),
            }
        normalized[name] = platforms

    return {"success": True, "data": normalized}
