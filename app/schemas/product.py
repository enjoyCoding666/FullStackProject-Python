"""产品模块的请求 / 响应 schema。"""

from datetime import datetime
from typing import Annotated

from pydantic import ConfigDict, Field, StringConstraints

from app.models.product import ProductStatus
from app.schemas.common import BaseSchema

# 产品名称：去掉首尾空白后长度为 1~64，与表字段 product.name 的长度一致
ProductName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)]


class ProductBase(BaseSchema):
    """产品的公共字段。"""

    name: ProductName = Field(description="产品名称", examples=["机械键盘"])
    remark: str = Field(default="", max_length=255, description="备注", examples=["茶轴，手感舒适"])
    status: ProductStatus = Field(default=ProductStatus.ENABLED, description="状态：1-启用，0-禁用")


class ProductCreate(ProductBase):
    """新增产品的请求体。"""


class ProductUpdate(BaseSchema):
    """更新产品的请求体：没有传的字段保持不变。"""

    name: ProductName | None = Field(default=None, description="产品名称")
    remark: str | None = Field(default=None, max_length=255, description="备注")
    status: ProductStatus | None = Field(default=None, description="状态：1-启用，0-禁用")


class ProductListQuery(BaseSchema):
    """产品列表的查询参数。"""

    page: int = Field(default=1, ge=1, description="页码，从 1 开始")
    size: int = Field(default=10, ge=1, le=100, description="每页条数，1~100")
    status: ProductStatus | None = Field(default=None, description="按状态筛选：1-启用，0-禁用")
    keyword: str | None = Field(default=None, max_length=64, description="按产品名称模糊搜索")
    remark: str | None = Field(default=None, max_length=255, description="按备注关键词模糊搜索")


class ProductPublic(BaseSchema):
    """产品的响应体，由 ORM 对象转换而来。

    不继承 ProductBase：请求和响应的结构各自独立演进，互不影响。
    """

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="主键 ID")
    name: str = Field(description="产品名称")
    remark: str = Field(description="备注")
    status: ProductStatus = Field(description="状态：1-启用，0-禁用")
    create_time: datetime = Field(description="创建时间")
    update_time: datetime = Field(description="更新时间")
