"""健康检查接口。"""

from fastapi import APIRouter
from sqlalchemy import text

from app.api.deps import SessionDep
from app.schemas.common import HealthResponse

router = APIRouter(tags=["系统"])


@router.get("/health", summary="健康检查")
async def health(db: SessionDep) -> HealthResponse:
    """会顺带执行一次数据库查询，数据库连不上时返回 500。"""
    await db.execute(text("SELECT 1"))
    return HealthResponse()
