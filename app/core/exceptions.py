# app/core/exceptions.py
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
import logging
import traceback
from typing import Any, Optional

# 导入配置
from app.core.config import settings

# ------------------------------
# 1. 配置日志（后面可以单独抽成 logging.py）
# ------------------------------
logger = logging.getLogger(__name__)


# ------------------------------
# 2. 自定义业务异常类（核心！）
# ------------------------------
class BusinessException(Exception):
    """
    自定义业务异常，用于抛出业务逻辑错误
    用法：raise BusinessException(code=40001, msg="用户名已存在")
    """

    def __init__(self, code: int, msg: str, data: Any = None):
        self.code = code  # 业务错误码（自定义，如 40001=参数错误，50000=服务器错误）
        self.msg = msg  # 错误提示信息
        self.data = data  # 可选：返回给前端的额外数据
        super().__init__(msg)


# ------------------------------
# 3. 统一响应格式工具函数（保持所有接口响应一致）
# ------------------------------
def unified_response(code: int, msg: str, data: Any = None) -> JSONResponse:
    return JSONResponse(
        status_code=200 if code == 200 else 400,  # HTTP 状态码：成功200，业务错误400，服务器错误500
        content={"code": code, "msg": msg, "data": data}
    )


# ------------------------------
# 4. 自定义业务异常处理器
# ------------------------------
async def business_exception_handler(request: Request, exc: BusinessException) -> JSONResponse:
    """处理 BusinessException"""
    # 记录日志（只记录关键信息，不记录堆栈）
    logger.warning(f"⚠️ 业务异常: {exc.code} - {exc.msg} | Path: {request.url.path}")

    return unified_response(code=exc.code, msg=exc.msg, data=exc.data)


# ------------------------------
# 5. FastAPI HTTPException 处理器
# ------------------------------
async def custom_http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """处理 FastAPI 自带的 HTTPException（如 404 Not Found, 401 Unauthorized）"""
    # 映射 HTTP 状态码到业务码（可选，也可以直接用 HTTP 状态码）
    business_code_map = {
        400: 40000,  # 请求参数错误
        401: 40100,  # 未授权
        403: 40300,  # 权限不足
        404: 40400,  # 资源不存在
        405: 40500,  # 请求方法不允许
        422: 42200,  # 数据验证失败（Pydantic）
        429: 42900,  # 请求过于频繁
    }

    business_code = business_code_map.get(exc.status_code, exc.status_code)
    error_msg = exc.detail or "请求失败"

    # 记录日志
    logger.warning(f"⚠️ HTTP异常: {exc.status_code} - {error_msg} | Path: {request.url.path}")

    return unified_response(code=business_code, msg=error_msg)


# ------------------------------
# 6. 全局未知异常处理器（最关键！）
# ------------------------------
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """处理所有未捕获的异常（如数据库错误、代码bug）"""
    # 1. 记录详细错误日志（包括堆栈信息，只在后端看，绝不返回给前端）
    error_detail = traceback.format_exc()
    logger.error(f"❌ 服务器异常 | Path: {request.url.path}\n{error_detail}")

    # 2. 分环境返回错误信息
    if settings.ENVIRONMENT == "development":
        # 开发环境：返回详细错误（方便调试）
        error_msg = f"服务器异常：{str(exc)}"
        error_data = {"detail": error_detail} if settings.DEBUG else None
    else:
        # 生产环境：只返回通用错误提示（绝对安全）
        error_msg = "服务器开小差了，请稍后再试"
        error_data = None

    # 3. 返回统一格式（HTTP 状态码固定为 500）
    return JSONResponse(
        status_code=500,
        content={"code": 50000, "msg": error_msg, "data": error_data}
    )