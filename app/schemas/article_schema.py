# app/schemas/article_schema.py
from pydantic import (
    BaseModel,
    Field,
    field_validator,
    ConfigDict
)
from datetime import datetime
from typing import Optional, List
import enum

# ------------------------------
# 1. 只导入 Category（不需要 UserSimple 了）
# ------------------------------
from .category_schema import Category
from .tag_schema import TagMini


# ------------------------------
# 2. 文章状态 Enum（保持不变）
# ------------------------------
class ArticleStatus(enum.IntEnum):
    DELETED = 0
    PUBLIC = 1
    PRIVATE = 2


# =========================================
# 文章【基础字段】
# =========================================
class ArticleBase(BaseModel):
    title: str
    content: str
    summary: Optional[str] = None
    cover: Optional[str] = None
    seo_keywords: Optional[str] = None
    status: ArticleStatus = ArticleStatus.PUBLIC

    # ------------------------------
    # 基础字段验证
    # ------------------------------
    @field_validator("title")
    def validate_title(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError("标题不能为空")
        if len(v) > 255:
            raise ValueError("标题最多255个字符")
        return v.strip()

    @field_validator("content")
    def validate_content(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError("内容不能为空")
        return v


# =========================================
# 文章【创建模型】
# =========================================
class ArticleCreate(ArticleBase):
    category_id: Optional[int] = None
    tag_slugs: Optional[List[str]] = None


# =========================================
# 文章【修改模型】
# =========================================
class ArticleUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    summary: Optional[str] = None
    cover: Optional[str] = None
    seo_keywords: Optional[str] = None
    status: Optional[ArticleStatus] = None
    category_id: Optional[int] = None
    tag_slugs: Optional[List[str]] = None

    # 复用验证器
    @field_validator("title")
    def validate_title(cls, v):
        if v is not None:
            if len(v.strip()) == 0:
                raise ValueError("标题不能为空")
            if len(v) > 255:
                raise ValueError("标题最多255个字符")
            return v.strip()
        return v

    @field_validator("content")
    def validate_content(cls, v):
        if v is not None and len(v.strip()) == 0:
            raise ValueError("内容不能为空")
        return v


class ArticleFeaturedUpdate(BaseModel):
    featured: bool


# =========================================
# 文章【列表模型】（统一用 nickname）
# =========================================
class Article(BaseModel):
    id: int
    title: str
    content: str
    summary: Optional[str] = None
    cover: Optional[str] = None
    seo_keywords: Optional[str] = None
    status: ArticleStatus
    is_featured: bool = False
    featured_at: Optional[datetime] = None
    nickname: Optional[str] = None  # 👈 直接用用户昵称
    category: Optional[Category] = None
    tags: List[TagMini] = Field(default_factory=list)
    view_count: int
    like_count: int
    collect_count: int
    created_at: datetime

    # ------------------------------
    # Pydantic v2 配置
    # ------------------------------
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "title": "我的第一篇文章",
                "content": "这是文章内容...",
                "summary": "这是文章摘要...",
                "cover": "/static/covers/article1.png",
                "seo_keywords": "Optional[str] = None",  # 加上就好了
                "status": 1,
                "nickname": "zhangsan_1234",  # 👈 示例用昵称
                "category": None,
                "view_count": 100,
                "like_count": 10,
                "collect_count": 5,
                "created_at": "2024-01-01T00:00:00Z"
            }
        }
    )


# =========================================
# 文章【详情模型】（统一用 nickname）
# =========================================
class ArticleDetail(BaseModel):
    id: int
    title: str
    content: str
    summary: Optional[str] = None
    seo_keywords: Optional[str] = None
    cover: Optional[str] = None
    status: ArticleStatus
    nickname: Optional[str] = None  # 👈 直接用用户昵称
    category: Optional[Category] = None
    view_count: int
    like_count: int
    collect_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    # ------------------------------
    # Pydantic v2 配置
    # ------------------------------
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "title": "我的第一篇文章",
                "content": "这是文章内容...",
                "summary": "这是文章摘要...",
                "seo_keywords": "技术,分享",
                "cover": "/static/covers/article1.png",
                "status": 1,
                "nickname": "zhangsan_1234",  # 👈 示例用昵称
                "category": None,
                "view_count": 100,
                "like_count": 10,
                "collect_count": 5,
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-02T00:00:00Z"
            }
        }
    )