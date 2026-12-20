"""ORM 基类与公共字段。"""

from datetime import datetime

from sqlalchemy import DateTime, MetaData, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# 约束 / 索引的命名规则，与 sql/ 下建表脚本的写法保持一致
NAMING_CONVENTION = {
    "ix": "idx_%(column_0_name)s",
    "uq": "uk_%(column_0_name)s",
    "pk": "pk_%(column_0_name)s",
}

_CURRENT_TIMESTAMP = text("CURRENT_TIMESTAMP")


class Base(DeclarativeBase):
    """所有 ORM 模型的基类。"""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class TimestampMixin:
    """为模型补充创建时间 / 更新时间。

    新增时两个时间都由数据库默认值生成；更新时由 ORM 写入当前时间，
    这样不依赖 MySQL 特有的 ON UPDATE CURRENT_TIMESTAMP（SQLite 没有这个特性）。
    """

    create_time: Mapped[datetime] = mapped_column(
        DateTime, server_default=_CURRENT_TIMESTAMP, comment="创建时间"
    )
    update_time: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=_CURRENT_TIMESTAMP,
        onupdate=_CURRENT_TIMESTAMP,
        comment="更新时间",
    )
