"""产品表模型，对应 sql/002_create_product.sql（修改表结构时两边要同步）。"""

from enum import IntEnum

from sqlalchemy import String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin
from app.db.types import PkBigInt, TinyIntUnsigned


class ProductStatus(IntEnum):
    """产品状态，取值与表字段 product.status 一致。"""

    DISABLED = 0
    ENABLED = 1


class Product(TimestampMixin, Base):
    """产品表。"""

    __tablename__ = "product"
    __table_args__ = {"comment": "产品表"}

    id: Mapped[int] = mapped_column(
        PkBigInt, primary_key=True, autoincrement=True, comment="主键 ID"
    )
    name: Mapped[str] = mapped_column(String(64), unique=True, comment="产品名称")
    remark: Mapped[str] = mapped_column(String(255), default="", server_default="", comment="备注")
    status: Mapped[int] = mapped_column(
        TinyIntUnsigned,
        default=ProductStatus.ENABLED.value,
        server_default=text("1"),
        comment="状态：1-启用，0-禁用",
    )

    def __repr__(self) -> str:
        return f"<Product id={self.id} name={self.name!r} status={self.status}>"
