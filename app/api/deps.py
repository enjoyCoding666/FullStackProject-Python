"""FastAPI 公共依赖。

在参数上使用这些别名即可完成注入，例如：

    async def list_products(db: SessionDep, service: ProductServiceDep) -> None: ...
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.services.product import ProductService

SessionDep = Annotated[AsyncSession, Depends(get_db_session)]
ProductServiceDep = Annotated[ProductService, Depends(ProductService)]
