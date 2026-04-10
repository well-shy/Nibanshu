# app/schemas/report_schema.py
from pydantic import (
    BaseModel,
    field_validator,
    ConfigDict
)
from datetime import datetime
from typing import Optional
import enum


# ------------------------------
# 1. 定义 Enum（同步 Report 模型）
# ------------------------------
class ReportReason(enum.Enum):
    SPAM = "垃圾内容"
    PORNOGRAPHY = "色情"
    VIOLENCE = "暴力"
    INFRINGEMENT = "侵权"
    OTHER = "其他"


class ReportStatus(enum.Enum):
    PENDING = "pending"
    RESOLVED = "resolved"
    REJECTED = "rejected"


# ------------------------------
# 2. 简化版用户 Schema（用于举报关联，避免敏感信息）
# ------------------------------
class UserSimple(BaseModel):
    id: int
    nickname: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ------------------------------
# 3. 简化版文章 Schema（用于举报关联）
# ------------------------------
class ArticleSimple(BaseModel):
    id: int
    title: str

    model_config = ConfigDict(from_attributes=True)


# =========================================
# 举报【基础字段】
# =========================================
class ReportBase(BaseModel):
    article_id: int
    reason: ReportReason  # 👈 改用 Enum
    content: Optional[str] = None

    # ------------------------------
    # 基础字段验证
    # ------------------------------
    @field_validator("content")
    def validate_content(cls, v):
        if v is not None and len(v) > 1000:
            raise ValueError("补充说明最多1000个字符")
        return v


# =========================================
# 举报【创建模型】（用户提交举报用）
# =========================================
class ReportCreate(ReportBase):
    # 👈 注意：不需要 user_id，从当前登录用户获取
    pass


# =========================================
# 举报【处理模型】（管理员用）
# =========================================
class ReportUpdate(BaseModel):
    status: ReportStatus  # 👈 改用 Enum
    # 可选：如果需要处理备注，可以加这个字段
    # admin_note: Optional[str] = None


# =========================================
# 举报【响应模型】（普通用户看自己的举报）
# =========================================
class Report(ReportBase):
    id: int
    user_id: int
    status: ReportStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "article_id": 10,
                "reason": "垃圾内容",
                "content": "这篇文章是广告",
                "user_id": 1,
                "status": "pending",
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z"
            }
        }
    )


# =========================================
# 举报【详情模型】（管理员看所有举报，包含处理信息）
# =========================================
class ReportDetail(ReportBase):
    id: int
    user_id: int
    user: Optional[UserSimple] = None  # 👈 关联举报用户
    article: Optional[ArticleSimple] = None  # 👈 关联被举报文章
    status: ReportStatus
    admin_id: Optional[int] = None  # 👈 处理人ID
    resolved_at: Optional[datetime] = None  # 👈 处理时间
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "article_id": 10,
                "article": {"id": 10, "title": "涉嫌广告的文章"},
                "reason": "垃圾内容",
                "content": "这篇文章是广告",
                "user_id": 1,
                "user": {"id": 1, "nickname": "zhangsan_1234"},
                "status": "resolved",
                "admin_id": 2,
                "resolved_at": "2024-01-02T00:00:00Z",
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-02T00:00:00Z"
            }
        }
    )