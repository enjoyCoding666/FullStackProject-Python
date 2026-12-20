"""健康检查与全局异常处理测试。"""

from collections.abc import AsyncGenerator

from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.main import app


async def test_health(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_unknown_route_returns_unified_error(client: AsyncClient) -> None:
    response = await client.get("/api/v1/not-exists")

    assert response.status_code == 404
    assert response.json() == {"code": 404, "message": "Not Found", "data": None}


async def test_unexpected_error_is_hidden_from_client() -> None:
    """未预期的异常统一返回 500，不把异常细节泄露给调用方。"""

    async def broken_session() -> AsyncGenerator[AsyncSession, None]:
        raise RuntimeError("boom: sensitive detail")
        yield  # pragma: no cover

    app.dependency_overrides[get_db_session] = broken_session
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    try:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/v1/products")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 500
    assert response.json() == {"code": 500, "message": "服务器内部错误", "data": None}
