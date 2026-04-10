# app/models/tag_model.py
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, UniqueConstraint, Index, Table
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime, UTC


article_tags_table = Table(
    "article_tags",
    Base.metadata,
    Column("article_id", Integer, ForeignKey("articles.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
    Column(
        "created_at",
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=True,
        comment="关联时间",
    ),
)


class Tag(Base):
    __tablename__ = "tags"
    __table_args__ = (
        UniqueConstraint("slug", name="uq_tag_slug"),
        Index("idx_tag_sort_name", "sort", "name"),
        {
            "comment": "单层标签（M3）",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(64), nullable=False, index=True, comment="展示名称")
    slug = Column(String(64), nullable=False, unique=True, index=True, comment="URL 段，小写+短横线")
    sort = Column(Integer, default=0, nullable=False, index=True, comment="列表排序，越小越前")
    is_disabled = Column(Boolean, default=False, nullable=False, index=True, comment="禁用后不可绑定新文")
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        comment="创建时间",
    )

    articles = relationship(
        "Article",
        secondary=article_tags_table,
        back_populates="tags",
    )
