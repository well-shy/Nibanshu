# app/models/collect_model.py
from sqlalchemy import Column, Integer, ForeignKey, DateTime, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime, UTC


class Collect(Base):
    __tablename__ = "collects"

    __table_args__ = (
        # 联合唯一约束（核心业务逻辑，必须保留！）
        UniqueConstraint("user_id", "article_id", name="unique_user_article_collect"),
        # 可选：给 created_at 加索引，优化“最近收藏”查询
        Index("idx_user_created", "user_id", "created_at"),
        {
            "comment": "用户收藏表",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_0900_ai_ci"
        },
    )

    id = Column(Integer, primary_key=True, index=True, comment="收藏ID")

    # 优化：外键显式指定 ondelete="CASCADE"
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),  # 👈 用户删除 → 收藏自动删除
        nullable=False,
        index=True,
        comment="用户ID"
    )
    article_id = Column(
        Integer,
        ForeignKey("articles.id", ondelete="CASCADE"),  # 👈 文章删除 → 收藏自动删除
        nullable=False,
        index=True,
        comment="文章ID"
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        comment="收藏时间",
        index=True  # 👈 给收藏时间加索引
    )

    # ------------------------------
    # 优化：关联加载策略改为 selectin（批量加载，避免 N+1）
    # ------------------------------
    user = relationship(
        "User",
        back_populates="collects",
        lazy="selectin"
    )
    article = relationship(
        "Article",
        back_populates="collects",
        lazy="selectin"
    )