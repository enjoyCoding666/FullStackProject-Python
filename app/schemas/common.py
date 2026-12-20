"""通用 schema：分页、错误响应等所有模块共用的结构。"""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

ItemT = TypeVar("ItemT")


class BaseSchema(BaseModel):
    """所有 schema 的基类。

    use_enum_values=True：枚举字段保存为其值本身（如 ProductStatus.ENABLED -> 1），
    这样 model_dump() 的结果可以直接交给 ORM，不需要再手动转换。
    """

    model_config = ConfigDict(use_enum_values=True)


class Page(BaseSchema, Generic[ItemT]):
    """统一分页响应。"""

    items: list[ItemT] = Field(description="当前页的数据列表")
    total: int = Field(description="总记录数")
    page: int = Field(description="页码，从 1 开始")
    size: int = Field(description="每页条数")


class ErrorResponse(BaseSchema):
    """统一错误响应。"""

    code: int = Field(description="错误码，与 HTTP 状态码一致")
    message: str = Field(description="错误信息")
    data: Any = Field(default=None, description="附加信息，例如参数校验失败的字段列表")


class HealthResponse(BaseSchema):
    """健康检查响应。"""

    status: str = Field(default="ok")
