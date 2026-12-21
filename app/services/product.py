"""产品模块的业务逻辑。"""

from collections.abc import Sequence

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.crud.product import ProductCRUD
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductListQuery, ProductUpdate


class ProductService:
    """产品的业务逻辑。

    职责：组织数据访问、处理业务规则（如名称不能重复）、把数据库异常翻译成业务异常。
    """

    def __init__(self) -> None:
        self.crud = ProductCRUD()

    async def get_product(self, db: AsyncSession, product_id: int) -> Product:
        """按 ID 查询产品，不存在时抛出 404。"""
        product = await self.crud.get_by_id(db, product_id)
        if product is None:
            raise NotFoundError(f"产品不存在：id={product_id}")
        return product

    async def list_products(
        self, db: AsyncSession, query: ProductListQuery
    ) -> tuple[Sequence[Product], int]:
        """分页查询产品列表。"""
        return await self.crud.paginate_products(
            db,
            page=query.page,
            size=query.size,
            status=query.status,
            keyword=query.keyword,
            remark=query.remark,
        )

    async def create_product(self, db: AsyncSession, data: ProductCreate) -> Product:
        """新增产品，名称已被占用时抛出 409。"""
        await self._ensure_name_unique(db, data.name)
        try:
            return await self.crud.create(db, data)
        except IntegrityError as exc:
            # 并发请求同时新增同名产品时上面的预检查拦不住，这里由唯一索引兜底
            raise ConflictError(f"产品名称已存在：{data.name}") from exc

    async def update_product(
        self, db: AsyncSession, product_id: int, data: ProductUpdate
    ) -> Product:
        """更新产品，名称改成已被占用的名称时抛出 409。"""
        product = await self.get_product(db, product_id)
        if data.name is not None and data.name != product.name:
            await self._ensure_name_unique(db, data.name, exclude_id=product_id)
        try:
            return await self.crud.update(db, product, data)
        except IntegrityError as exc:
            raise ConflictError(f"产品名称已存在：{data.name}") from exc

    async def delete_product(self, db: AsyncSession, product_id: int) -> None:
        """删除产品，不存在时抛出 404。"""
        product = await self.get_product(db, product_id)
        await self.crud.delete(db, product)

    async def _ensure_name_unique(
        self, db: AsyncSession, name: str, exclude_id: int | None = None
    ) -> None:
        if await self.crud.exists_by_name(db, name, exclude_id):
            raise ConflictError(f"产品名称已存在：{name}")
