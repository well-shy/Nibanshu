# app/models/article_model.py
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Enum, UniqueConstraint, Index, Boolean
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.tag_model import article_tags_table
from datetime import datetime, UTC
import enum


# ------------------------------
# 1. 定义 Status Enum（增强可读性）
# ------------------------------
class ArticleStatus(enum.IntEnum):
    DELETED = 0
    PUBLIC = 1
    PRIVATE = 2


class Article(Base):
    __tablename__ = "articles"
    __table_args__ = (
        # 复合索引（优化常见查询）
        Index("idx_user_status_created", "user_id", "status", "created_at"),
        Index("idx_status_created", "status", "created_at"),
        # 唯一约束
        UniqueConstraint("slug", name="uq_article_slug"),
        {
            "comment": "文章表",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_0900_ai_ci"
        }
    )

    id = Column(Integer, primary_key=True, index=True, comment="主键ID")

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True, comment="用户ID")
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True, index=True, comment="分类ID")

    # ------------------------------
    # 2. 优化关联加载策略（解决 N+1 查询）
    # lazy="selectin"：批量加载，性能最好（推荐）
    # ------------------------------
    user = relationship("User", back_populates="articles", lazy="selectin")
    category = relationship("Category", back_populates="articles", lazy="selectin")
    tags = relationship("Tag", secondary=article_tags_table, back_populates="articles", lazy="selectin")

    title = Column(String(255), nullable=False, comment="标题")
    summary = Column(String(500), nullable=True, comment="文章摘要（列表页显示）")  # 新增
    content = Column(Text, nullable=False, comment="内容")
    seo_keywords = Column(String(255), nullable=True, comment="SEO关键字")
    cover = Column(String(255), nullable=True, default=None, comment="封面图")  # 优化：默认值改为 NULL
    slug = Column(String(255), index=True, nullable=True, comment="URL别名(SEO)")  # 唯一约束在 __table_args__ 中
    status = Column(
        Enum(ArticleStatus),
        nullable=False,
        default=ArticleStatus.PUBLIC,
        index=True,
        comment="0=删除 1=公开 2=私密"
    )  # 优化：改用 Enum

    view_count = Column(Integer, default=0, comment="浏览量")
    like_count = Column(Integer, default=0, comment="点赞数")
    collect_count = Column(Integer, default=0, comment="收藏数")
    source = Column(String(255), nullable=True, comment="文章来源（转载时用）")  # 新增：可选

    # M1 首页精选（管理员标记；超过 FEATURED_MAX_DAYS 自动不参与精选区展示）
    is_featured = Column(Boolean, nullable=False, default=False, comment="是否首页精选")
    featured_at = Column(DateTime(timezone=True), nullable=True, comment="精选标记时间")

    # 级联删除保持不变
    likes = relationship("Like", back_populates="article", cascade="all, delete-orphan")
    collects = relationship("Collect", back_populates="article", cascade="all, delete-orphan")
    histories = relationship("History", back_populates="article", cascade="all, delete-orphan")
    # 在 app/models/article.py 中添加
    reports = relationship("Report", back_populates="article", cascade="all, delete-orphan")

    # 时间字段（保持不变，做得很好！）
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        comment="创建时间",
        index=True
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        comment="更新时间",
        index=True  # 新增：给 updated_at 加索引
    )

    # ------------------------------
    # 安全的关联属性（保持不变，做得很好！）
    # ------------------------------
    @property
    def nickname(self):
        return self.user.nickname if self.user else None

    @property
    def username(self):
        return self.user.username if self.user else None

    @property
    def avatar(self):
        return self.user.avatar if self.user else None