"""API 连通性诊断脚本 —— 直接测试 SteamDT 和 CSFloat API"""

import asyncio
import httpx
from config import settings

STEAMDT_URL = f"{settings.steamdt_base_url}/skins/price"
CSFLOAT_URL = f"{settings.csfloat_base_url}/listings/price-list"

TEST_SKINS = [
    "AK-47 | Redline (Field-Tested)",
    "M4A1-S | Printstream (Minimal Wear)",
    "AWP | Asiimov (Field-Tested)",
]


async def test_steamdt():
    """测试 SteamDT API"""
    print("=" * 60)
    print("[TEST] 测试 SteamDT API")
    print(f"   URL: {STEAMDT_URL}")
    print(f"   Key: {settings.steamdt_api_key[:8]}...{settings.steamdt_api_key[-4:] if len(settings.steamdt_api_key) > 12 else '(太短)'}")
    print(f"   Body: {TEST_SKINS}")
    print()

    if not settings.steamdt_api_key:
        print("[FAIL] 未配置 STEAMDT_API_KEY")
        return

    headers = {
        "Authorization": f"Bearer {settings.steamdt_api_key}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(STEAMDT_URL, json={"market_hash_names": TEST_SKINS}, headers=headers)
            print(f"   HTTP 状态码: {resp.status_code}")
            print(f"   Content-Type: {resp.headers.get('content-type', 'unknown')}")
            data = resp.json()
            print(f"   code: {data.get('code')}")
            print(f"   msg: {data.get('msg', 'N/A')}")

            if data.get("code") == 0:
                items = data.get("data", {})
                print(f"   返回饰品数: {len(items)}")
                for name, platforms in list(items.items())[:2]:
                    print(f"   ├─ {name}")
                    for k, v in (platforms or {}).items():
                        if isinstance(v, dict) and v.get("price"):
                            print(f"   │    {k}: ¥{v['price']}")
                    print()
            else:
                print(f"   [FAIL] API 返回错误: {data}")
    except httpx.HTTPStatusError as e:
        print(f"   [FAIL] HTTP 错误: {e.response.status_code} {e.response.text[:300]}")
    except Exception as e:
        print(f"   [FAIL] 请求失败: {e}")


async def test_csfloat():
    """测试 CSFloat API"""
    print("=" * 60)
    print("[TEST] 测试 CSFloat API")
    print(f"   URL: {CSFLOAT_URL}")
    print(f"   Key: {settings.csfloat_api_key[:8] if settings.csfloat_api_key else '(空)'}...")

    if not settings.csfloat_api_key or "your_csfloat" in settings.csfloat_api_key:
        print("⚠️  未配置有效的 CSFLOAT_API_KEY，跳过")
        return

    headers = {
        "Authorization": f"Bearer {settings.csfloat_api_key}",
        "Accept": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(CSFLOAT_URL, headers=headers)
            print(f"   HTTP 状态码: {resp.status_code}")
            data = resp.json()
            items = data if isinstance(data, list) else data.get("data", data.get("items", []))
            print(f"   返回条目总数: {len(items)}")

            # 匹配测试饰品
            matched = 0
            for name in TEST_SKINS:
                for item in items:
                    if isinstance(item, dict) and item.get("market_hash_name") == name:
                        price_raw = item.get("price", item.get("lowest_price", 0))
                        price_usd = float(price_raw) / 100.0 if price_raw > 100 else float(price_raw)
                        print(f"   ├─ {name}: ${price_usd:.2f}")
                        matched += 1
                        break
            if matched == 0:
                print(f"   ⚠️  测试饰品未在价格列表中匹配到")
                if items and isinstance(items[0], dict):
                    print(f"   第一条样例: {items[0]}")
    except httpx.HTTPStatusError as e:
        print(f"   [FAIL] HTTP 错误: {e.response.status_code} {e.response.text[:300]}")
    except Exception as e:
        print(f"   [FAIL] 请求失败: {e}")


async def main():
    print()
    print("╔══════════════════════════════════════════════════════╗")
    print("║        CsMessageCatcher API 连通性诊断              ║")
    print("╚══════════════════════════════════════════════════════╝")
    print()

    await test_steamdt()
    print()
    await test_csfloat()
    print()
    print("=" * 60)
    print("诊断完成。根据结果判断：")
    print("  - 国内表无数据 → SteamDT API 不通或返回格式不匹配")
    print("  - 国外表无数据 → CSFloat API 不通或 Key 未配置")
    print()


if __name__ == "__main__":
    asyncio.run(main())
