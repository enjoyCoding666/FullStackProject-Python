"""项目通用的列类型。

目标数据库是 MySQL，但测试使用 SQLite，个别类型需要按方言分别渲染：

- SQLite 里只有 ``INTEGER`` 主键才能自增，``BIGINT`` 不行；
- MySQL 方言自带的类型（如 ``TINYINT``）无法在 SQLite 上渲染。

新模型请优先使用这里定义的类型，保证同一份模型在两种数据库上都能建表。
"""

from sqlalchemy import BigInteger, Integer, SmallInteger
from sqlalchemy.dialects import mysql

#: 自增主键，MySQL 上为 BIGINT UNSIGNED
PkBigInt = (
    BigInteger().with_variant(Integer, "sqlite").with_variant(mysql.BIGINT(unsigned=True), "mysql")
)

#: 小范围非负整数（状态、类型等），MySQL 上为 TINYINT UNSIGNED
TinyIntUnsigned = SmallInteger().with_variant(mysql.TINYINT(unsigned=True), "mysql")
