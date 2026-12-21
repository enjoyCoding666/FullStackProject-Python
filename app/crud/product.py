"""产品表的数据访问。"""

from collections.abc import Sequence

from sqlalchemy import ColumnElement, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


def _escape_like(keyword: str) -> str:
    """转义 LIKE 的通配符，避免用户输入的 % 和 _ 被当成通配符。"""
    return keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class ProductCRUD(CRUDBase[Product, ProductCreate, ProductUpdate]):
    """产品表的数据访问。"""

    def __init__(self) -> None:
        super().__init__(Product)

    async def exists_by_name(
        self, db: AsyncSession, name: str, exclude_id: int | None = None
    ) -> bool:
        """判断名称是否已被占用；exclude_id 用于更新时排除产品自身。"""
        stmt = select(Product.id).where(Product.name == name)
        if exclude_id is not None:
            stmt = stmt.where(Product.id != exclude_id)
        return (await db.execute(stmt.limit(1))).first() is not None

    async def paginate_products(
        self,
        db: AsyncSession,
        *,
        page: int,
        size: int,
        status: int | None = None,
        keyword: str | None = None,
        remark: str | None = None,
    ) -> tuple[Sequence[Product], int]:
        """按条件分页查询，结果按 id 升序。"""
        conditions: list[ColumnElement[bool]] = []
        if status is not None:
            conditions.append(Product.status == status)
        if keyword:
            conditions.append(Product.name.like(f"%{_escape_like(keyword)}%", escape="\\"))
        if remark:
            conditions.append(Product.remark.like(f"%{_escape_like(remark)}%", escape="\\"))
        stmt = select(Product).where(*conditions).order_by(Product.id)
        return await self.paginate(db, stmt, page=page, size=size)
