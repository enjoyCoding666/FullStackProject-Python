"""v1 路由汇总：新增模块的 router 后在这里注册。"""

from fastapi import APIRouter

from app.api.v1.endpoints import health, product

v1_router = APIRouter()
v1_router.include_router(health.router)
v1_router.include_router(product.router)
