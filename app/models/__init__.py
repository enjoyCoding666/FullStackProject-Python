"""ORM 模型。

在这里导入各个模型，把它们注册到 Base.metadata 上。
新增模型后记得在 __all__ 中补充导出。
"""

from app.models.product import Product, ProductStatus

__all__ = ["Product", "ProductStatus"]
