"""通用 CRUD 基类。"""

from collections.abc import Sequence
from typing import Generic, TypeVar

from pydantic import BaseModel
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Base

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """封装最常见的单表数据访问操作，各模块继承后按需扩展。

    这里的方法只 flush 不 commit，事务由请求入口统一提交，见 app/db/session.py。
    """

    def __init__(self, model: type[ModelType]) -> None:
        self.model = model

    async def get_by_id(self, db: AsyncSession, id_: int) -> ModelType | None:
        """按主键查询，查不到返回 None。"""
        return await db.get(self.model, id_)

    async def create(self, db: AsyncSession, obj_in: CreateSchemaType) -> ModelType:
        """新增一条记录，返回带主键和默认值的新对象。"""
        db_obj = self.model(**obj_in.model_dump())
        db.add(db_obj)
        await db.flush()
        await db.refresh(db_obj)
        return db_obj

    async def update(
        self, db: AsyncSession, db_obj: ModelType, obj_in: UpdateSchemaType
    ) -> ModelType:
        """更新记录，只覆盖请求体中实际传入的字段。"""
        for field, value in obj_in.model_dump(exclude_unset=True).items():
            setattr(db_obj, field, value)
        await db.flush()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: AsyncSession, db_obj: ModelType) -> None:
        """删除记录。"""
        await db.delete(db_obj)
        await db.flush()

    async def paginate(
        self, db: AsyncSession, stmt: Select[ModelType], *, page: int, size: int
    ) -> tuple[Sequence[ModelType], int]:
        """对任意查询语句分页，返回 (当前页记录, 总记录数)。"""
        count_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
        total = int(await db.scalar(count_stmt) or 0)
        items = (await db.execute(stmt.offset((page - 1) * size).limit(size))).scalars().all()
        return items, total
