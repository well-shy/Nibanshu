# app/models/history_model.py
from sqlalchemy import Column, Integer, ForeignKey, DateTime, UniqueConstraint, Index, text
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime, UTC


class History(Base):
    __tablename__ = "histories"

    __table_args__ = (
        # 联合唯一约束：一个用户对一篇文章只有一条历史
        UniqueConstraint("user_id", "article_id", name="unique_user_article_history"),
        # ✅ 修复索引：降序索引正确写法（SQLAlchemy 标准语法）
        Index("idx_user_visited", "user_id", text("visited_at DESC")),
        {
            "comment": "用户浏览历史表",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_0900_ai_ci"
        },
    )

    id = Column(Integer, primary_key=True, index=True, comment="历史记录ID")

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

    visited_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        comment="最后浏览时间",
        index=True
    )

    # 关联关系
    user = relationship(
        "User",
        back_populates="histories",
        lazy="selectin"
    )
    article = relationship(
        "Article",
        back_populates="histories",
        lazy="selectin"
    )