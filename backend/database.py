"""数据库连接与 session 管理"""

from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text

from config import settings

# SQLite 数据库文件路径（由 config 中的 sqlite URL 解析）
DB_FILE = Path(settings.database_url.replace("sqlite+aiosqlite:///", ""))

engine = create_async_engine(settings.database_url, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# SQL 脚本路径
SQL_DIR = Path(__file__).resolve().parent / "sql"
INIT_SQL = SQL_DIR / "init.sql"


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncSession:
    async with async_session() as session:
        yield session


async def init_db():
    """启动时自动建表（SQLAlchemy ORM 方式）"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def init_db_from_sql():
    """
    直接执行 init.sql 脚本建表 + 建索引（纯 SQL 方式）。
    适用于需要手动控制 DDL 的场景，或者用 sqlite3 命令行初始化的场景。
    """
    sql_content = INIT_SQL.read_text(encoding="utf-8")
    # 按分号分割多条语句, 逐条执行
    statements = [s.strip() for s in sql_content.split(";") if s.strip()]
    async with async_session() as session:
        for stmt in statements:
            # 跳过纯注释行
            if stmt.startswith("--"):
                continue
            await session.execute(text(stmt))
        await session.commit()
