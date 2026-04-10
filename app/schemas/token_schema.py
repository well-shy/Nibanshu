# app/schemas/token_schema.py
from pydantic import (
    BaseModel,
    ConfigDict
)
from typing import Optional


# =========================================
# 登录成功返回的【双 Token】结构
# =========================================
class Token(BaseModel):
    """登录成功返回给前端/APP的 Token 结构（双 Token）"""
    access_token: str
    refresh_token: str  # 👈 新增：刷新 Token，用于延长登录状态
    token_type: str = "bearer"

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer"
            }
        }
    )


# =========================================
# 刷新 Token 的请求结构
# =========================================
class RefreshTokenRequest(BaseModel):
    """刷新 Token 的请求结构"""
    refresh_token: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
            }
        }
    )


# =========================================
# JWT 内部存储的数据
# =========================================
class TokenData(BaseModel):
    """JWT 内部存储的数据（解密后拿到）"""
    user_id: Optional[int] = None

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "user_id": 1
            }
        }
    )