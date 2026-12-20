"""应用配置。"""

from functools import lru_cache
from typing import Annotated

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置。

    取值优先级：环境变量 > 项目根目录的 .env 文件 > 这里写的默认值。
    配置项名称与环境变量同名（不区分大小写），完整说明见 .env.example。
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ---------- 应用 ----------
    APP_NAME: str = "FullStack Project API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"
    # NoDecode：不按 JSON 解析，允许在 .env 里直接写成逗号分隔的字符串
    CORS_ORIGINS: Annotated[list[str], NoDecode] = ["*"]

    # ---------- 数据库 ----------
    # 本地开发的默认值，实际环境请通过 .env 或环境变量覆盖
    DATABASE_URL: str = (
        "mysql+aiomysql://root:123456@localhost:3306/fullstack_project?charset=utf8mb4"
    )
    DB_ECHO: bool = False
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_RECYCLE: int = 3600
    DB_POOL_PRE_PING: bool = True

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def _split_origins(cls, value: object) -> object:
        """支持逗号分隔的写法，例如 CORS_ORIGINS=http://a.com,http://b.com。"""
        if isinstance(value, str) and not value.startswith("["):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    """返回全局唯一的配置实例。"""
    return Settings()


settings = get_settings()
