from pydantic import BaseModel, ConfigDict
from typing import Any, Optional, Generic, TypeVar

# 泛型：支持任意数据类型
T = TypeVar("T")

# ==============================
# 通用响应基础模型
# ==============================
class BaseResponse(BaseModel):
    """基础响应模型"""
    code: int = 200
    msg: str = "操作成功"
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "code": 200,
                "msg": "操作成功"
            }
        }
    )

# ==============================
# 带数据的成功响应模型（泛型）
# ==============================
class ResponseModel(BaseResponse, Generic[T]):
    """带数据的统一响应模型"""
    data: Optional[T] = None
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "code": 200,
                "msg": "操作成功",
                "data": {}
            }
        }
    )

# ==============================
# 快捷响应函数（完全兼容你现有代码）
# ==============================
def success(
    data: Any = None,
    msg: str = "操作成功",
    code: int = 200
) -> dict:
    """
    成功响应
    :param data: 返回数据
    :param msg: 提示信息
    :param code: 状态码
    """
    return {
        "code": code,
        "msg": msg,
        "data": data or {}
    }


def error(
    msg: str = "操作失败",
    code: int = 400,
    data: Any = None
) -> dict:
    """
    失败响应
    :param msg: 错误信息
    :param code: 错误码
    :param data: 附加数据
    """
    return {
        "code": code,
        "msg": msg,
        "data": data or {}
    }