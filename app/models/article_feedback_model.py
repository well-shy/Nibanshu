from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint, Index
from datetime import datetime, UTC

from app.core.database import Base


class ArticleFeedback(Base):
    __tablename__ = "article_feedbacks"
    __table_args__ = (
        UniqueConstraint("user_id", "article_id", name="uq_user_article_feedback"),
        Index("idx_article_reaction", "article_id", "reaction"),
        {
            "comment": "文章轻反馈表",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_0900_ai_ci",
        },
    )

    id = Column(Integer, primary_key=True, index=True, comment="主键ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True, comment="用户ID")
    article_id = Column(Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, index=True, comment="文章ID")
    reaction = Column(String(20), nullable=False, index=True, comment="轻反馈类型")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False, comment="创建时间")
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
        comment="更新时间"
    )
