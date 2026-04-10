from sqlalchemy import Column, DateTime, ForeignKey, Integer, UniqueConstraint
from app.core.database import Base
from datetime import datetime, UTC


class ArticleViewUserDedupe(Base):
    """登录用户：对同一篇文章在短时间窗口内只计一次阅读量（与 Cookie 匿名去重窗口一致）。"""

    __tablename__ = "article_view_user_dedupe"
    __table_args__ = (
        UniqueConstraint("user_id", "article_id", name="uq_article_view_user_dedupe"),
        {
            "comment": "登录用户文章阅读量去重",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_0900_ai_ci",
        },
    )

    id = Column(Integer, primary_key=True, index=True, comment="主键")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    article_id = Column(Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, index=True)
    last_counted_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        comment="上次因该用户访问而执行 view_count+1 的时间",
    )
