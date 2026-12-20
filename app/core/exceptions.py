"""统一异常与全局异常处理器。"""

import logging
from http import HTTPStatus
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import JSONResponse

from app.schemas.common import ErrorResponse

logger = logging.getLogger(__name__)


class ApiError(Exception):
    """业务异常基类，由全局异常处理器转换成统一格式的响应。"""

    status_code: int = HTTPStatus.BAD_REQUEST
    message: str = "请求参数错误"

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.message)
        self.message = message or self.message


class NotFoundError(ApiError):
    """资源不存在（404）。"""

    status_code: int = HTTPStatus.NOT_FOUND
    message = "资源不存在"


class ConflictError(ApiError):
    """资源冲突，例如唯一键重复（409）。"""

    status_code: int = HTTPStatus.CONFLICT
    message = "资源冲突"


def error_response(status_code: int, message: str, data: Any = None) -> JSONResponse:
    """构造统一格式的错误响应：{code, message, data}。"""
    return JSONResponse(
        status_code=status_code,
        content=ErrorResponse(code=status_code, message=message, data=data).model_dump(),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """注册全局异常处理器，保证所有错误都返回统一结构。"""

    @app.exception_handler(ApiError)
    async def handle_api_error(request: Request, exc: ApiError) -> JSONResponse:
        return error_response(exc.status_code, exc.message)

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        # 例如访问不存在的路由时，框架自己抛出的 404
        return error_response(exc.status_code, str(exc.detail))

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = [
            {
                "field": ".".join(str(part) for part in error["loc"]),
                "message": error["msg"],
                "type": error["type"],
            }
            for error in exc.errors()
        ]
        return error_response(HTTPStatus.UNPROCESSABLE_ENTITY, "请求参数校验失败", data=errors)

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        # 对外隐藏异常细节；exc_info=True 会带上堆栈，方便排查
        logger.error("未处理的异常：%s %s", request.method, request.url.path, exc_info=True)
        return error_response(HTTPStatus.INTERNAL_SERVER_ERROR, "服务器内部错误")
