"""项目配置，通过环境变量或 .env 文件加载"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    # SteamDT API（国内平台价格: C5 / Buff / UU）
    steamdt_api_key: str = ""
    steamdt_base_url: str = "https://open.steamdt.com"

    # CSFloat API（国外平台价格, 单位: 美元）
    csfloat_api_key: str = ""
    csfloat_base_url: str = "https://csfloat.com/api/v1"

    # 汇率: 1 USD = ? CNY（默认 7.25, 可手动覆盖）
    usd_to_cny: float = 7.25

    # 平台手续费（用于计算实际套利利润）
    fee_domestic: float = 0.02   # 国内平台平均手续费 2%
    fee_foreign: float = 0.025   # CSFloat 手续费约 2.5%

    # 自动同步间隔（分钟）, 0 = 不自动同步
    auto_sync_interval_minutes: int = 10

    # 数据库
    database_url: str = "sqlite+aiosqlite:///./skins.db"

    # 服务端口
    host: str = "0.0.0.0"
    port: int = 8000


settings = Settings()
