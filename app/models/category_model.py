# app/models/category_model.py
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, UniqueConstraint, Index, Boolean
# 👇 新增：导入 desc 函数
from sqlalchemy import desc
from sqlalchemy.orm import relationship, column_property
from sqlalchemy import select, func
from app.core.database import Base
from datetime import datetime, UTC


class Category(Base):
    __tablename__ = "categories"
    __table_args__ = (
        # 唯一约束
        UniqueConstraint("slug", name="uq_category_slug"),
        # 👇 修复：正确写法！用字符串列名 + desc 函数，无类名引用
        Index("idx_sort_created", "sort", desc("created_at")),
        {
            "comment": "文章分类表",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_0900_ai_ci"
        }
    )

    id = Column(Integer, primary_key=True, index=True, comment="分类ID")
    name = Column(String(100), unique=True, nullable=False, index=True, comment="分类名称")
    slug = Column(String(100), index=True, nullable=True, comment="URL别名(SEO)")
    description = Column(String(500), nullable=True, comment="分类描述")
    sort = Column(Integer, default=0, index=True, comment="排序权重（越小越靠前）")
    is_deleted = Column(Boolean, default=False, index=True, comment="是否软删除")

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        comment="创建时间"
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        comment="更新时间"
    )

    # ------------------------------
    # 关联文章
    # ------------------------------
    articles = relationship(
        "Article",
        back_populates="category",
        passive_deletes=True,
        lazy="selectin"
    )

    # ------------------------------
    # 获取分类下的文章数量
    # ------------------------------
    @property
    def article_count(self):
        return len(self.articles) if self.articles else 0