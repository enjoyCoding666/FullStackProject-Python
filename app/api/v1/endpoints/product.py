"""产品管理接口。"""

from http import HTTPStatus
from typing import Annotated, Any

from fastapi import APIRouter, Path, Query

from app.api.deps import ProductServiceDep, SessionDep
from app.schemas.common import ErrorResponse, Page
from app.schemas.product import ProductCreate, ProductListQuery, ProductPublic, ProductUpdate

router = APIRouter(prefix="/products", tags=["产品管理"])

ProductID = Annotated[int, Path(ge=1, description="产品 ID")]

# 写在接口文档里的错误响应说明
NOT_FOUND_RESPONSE: dict[int | str, dict[str, Any]] = {
    HTTPStatus.NOT_FOUND: {"model": ErrorResponse, "description": "产品不存在"},
}
CONFLICT_RESPONSE: dict[int | str, dict[str, Any]] = {
    HTTPStatus.CONFLICT: {"model": ErrorResponse, "description": "产品名称已被占用"},
}


@router.get("", summary="分页查询产品列表")
async def list_products(
    db: SessionDep,
    service: ProductServiceDep,
    query: Annotated[ProductListQuery, Query()],
) -> Page[ProductPublic]:
    """支持按状态筛选、按名称或备注关键词模糊搜索。"""
    items, total = await service.list_products(db, query)
    return Page(
        items=[ProductPublic.model_validate(item) for item in items],
        total=total,
        page=query.page,
        size=query.size,
    )


@router.get("/{product_id}", summary="查询产品详情", responses=NOT_FOUND_RESPONSE)
async def get_product(
    product_id: ProductID, db: SessionDep, service: ProductServiceDep
) -> ProductPublic:
    return ProductPublic.model_validate(await service.get_product(db, product_id))


@router.post(
    "",
    status_code=HTTPStatus.CREATED,
    summary="新增产品",
    responses=CONFLICT_RESPONSE,
)
async def create_product(
    data: ProductCreate, db: SessionDep, service: ProductServiceDep
) -> ProductPublic:
    return ProductPublic.model_validate(await service.create_product(db, data))


@router.put(
    "/{product_id}",
    summary="更新产品（没有传的字段保持不变）",
    responses={**NOT_FOUND_RESPONSE, **CONFLICT_RESPONSE},
)
async def update_product(
    product_id: ProductID, data: ProductUpdate, db: SessionDep, service: ProductServiceDep
) -> ProductPublic:
    return ProductPublic.model_validate(await service.update_product(db, product_id, data))


@router.delete(
    "/{product_id}",
    status_code=HTTPStatus.NO_CONTENT,
    summary="删除产品",
    responses=NOT_FOUND_RESPONSE,
)
async def delete_product(product_id: ProductID, db: SessionDep, service: ProductServiceDep) -> None:
    await service.delete_product(db, product_id)
