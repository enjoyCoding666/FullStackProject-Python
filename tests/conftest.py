"""pytest 公共夹具。"""

import os
from collections.abc import AsyncIterator
from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.db import session as db_session
from app.db.base import Base
from app.main import app
from app.models import Product

# 默认使用内存 SQLite，不需要安装 MySQL。
# 设置环境变量 TEST_DATABASE_URL（指向一个专用的空库）后，同一套测试会对真实 MySQL 执行，
# 例如在 .env 同级目录执行：
#   TEST_DATABASE_URL="mysql+aiomysql://root:密码@主机:3306/测试库名" uv run pytest
# 测试过程中会反复建表、删表，千万不要指向存有数据的库。
DEFAULT_TEST_DATABASE_URL = "sqlite+aiosqlite://"

# 与 sql/003_init_product_data.sql 中的初始数据保持一致
SEEDED_PRODUCTS = [
    {"name": "笔记本电脑", "remark": "14 英寸，16G 内存，办公首选", "status": 1},
    {"name": "机械键盘", "remark": "茶轴，手感舒适，适合长时间输入", "status": 1},
    {"name": "无线鼠标", "remark": "轻巧便携，续航长", "status": 0},
    {"name": "显示器", "remark": "27 英寸，2K 分辨率", "status": 1},
    {"name": "桌面音箱", "remark": "音质清晰，支持蓝牙连接", "status": 1},
]


def _create_test_engine() -> AsyncEngine:
    url = os.environ.get("TEST_DATABASE_URL", DEFAULT_TEST_DATABASE_URL)
    options: dict[str, Any] = {}
    if url == DEFAULT_TEST_DATABASE_URL:
        # 内存库必须使用 StaticPool，让所有连接共享同一个内存库
        options["poolclass"] = StaticPool
    return create_async_engine(url, **options)


@pytest.fixture
async def client(monkeypatch: pytest.MonkeyPatch) -> AsyncIterator[AsyncClient]:
    """预置了 SEEDED_PRODUCTS 数据的测试客户端，每个测试独享一份干净的表。"""
    engine = _create_test_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    async with session_factory() as session, session.begin():
        session.add_all(Product(**product) for product in SEEDED_PRODUCTS)

    # 只替换会话工厂，get_db_session 自身的提交 / 回滚逻辑照常执行
    monkeypatch.setattr(db_session, "AsyncSessionLocal", session_factory)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as async_client:
        yield async_client

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()
