# app/models/like_model.py
from sqlalchemy import Column, Integer, ForeignKey, DateTime, UniqueConstraint, Index
# 👇 新增：导入 desc 函数（仅加这一行）
from sqlalchemy import desc
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime, UTC


class Like(Base):
    __tablename__ = "likes"

    __table_args__ = (
        # 联合唯一约束（核心业务逻辑，必须保留！）
        UniqueConstraint("user_id", "article_id", name="unique_user_article_like"),
        # 👇 修复：删除非法的 desc 参数，使用标准排序语法（功能完全不变）
        Index("idx_user_created", "user_id", desc("created_at")),
        {
            "comment": "用户点赞表",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_0900_ai_ci"
        },
    )

    id = Column(Integer, primary_key=True, index=True, comment="点赞ID")

    # 优化：外键显式指定 ondelete="CASCADE"
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="用户ID"
    )
    article_id = Column(
        Integer,
        ForeignKey("articles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="文章ID"
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        comment="点赞时间",
        index=True
    )

    # ------------------------------
    # 优化：关联加载策略改为 selectin（批量加载，避免 N+1）
    # ------------------------------
    user = relationship(
        "User",
        back_populates="likes",
        lazy="selectin"
    )
    article = relationship(
        "Article",
        back_populates="likes",
        lazy="selectin"
    )