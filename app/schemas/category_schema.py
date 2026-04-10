# app/schemas/category_schema.py
from typing import Optional
from pydantic import (
    BaseModel,
    field_validator,
    ConfigDict
)
from datetime import datetime
import re


# =========================================
# 分类【基础字段】
# =========================================
class CategoryBase(BaseModel):
    name: str
    slug: Optional[str] = None
    description: Optional[str] = None  # 👈 同步：新增分类描述
    sort: Optional[int] = 0

    # ------------------------------
    # 基础字段验证
    # ------------------------------
    @field_validator("name")
    def validate_name(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError("分类名称不能为空")
        if len(v) > 100:
            raise ValueError("分类名称最多100个字符")
        return v.strip()

    @field_validator("slug")
    def validate_slug(cls, v):
        if v is not None:
            v = v.strip()
            if len(v) > 100:
                raise ValueError("URL别名最多100个字符")
            # 只允许字母、数字、下划线、连字符
            if not re.match(r"^[a-zA-Z0-9_-]*$", v):
                raise ValueError("URL别名只能包含字母、数字、下划线和连字符")
        return v


# =========================================
# 分类【创建模型】
# =========================================
class CategoryCreate(CategoryBase):
    pass


# =========================================
# 分类【修改模型】
# =========================================
class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None  # 👈 同步：新增描述
    sort: Optional[int] = None

    # 复用验证器（只在字段有值时验证）
    @field_validator("name")
    def validate_name(cls, v):
        if v is not None:
            if len(v.strip()) == 0:
                raise ValueError("分类名称不能为空")
            if len(v) > 100:
                raise ValueError("分类名称最多100个字符")
            return v.strip()
        return v

    @field_validator("slug")
    def validate_slug(cls, v):
        if v is not None:
            v = v.strip()
            if len(v) > 100:
                raise ValueError("URL别名最多100个字符")
            if not re.match(r"^[a-zA-Z0-9_-]*$", v):
                raise ValueError("URL别名只能包含字母、数字、下划线和连字符")
        return v


# =========================================
# 分类【响应模型】
# =========================================
class Category(CategoryBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    # ------------------------------
    # Pydantic v2 配置
    # ------------------------------
    model_config = ConfigDict(
        from_attributes=True,  # 替代 orm_mode=True
        json_schema_extra={
            "example": {
                "id": 1,
                "name": "技术分享",
                "slug": "tech-share",
                "description": "分享技术相关的文章",
                "sort": 0,
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-02T00:00:00Z"
            }
        }
    )