# app/models/report_model.py
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, UniqueConstraint, Index, Boolean
# 👇 仅新增这一行导入
from sqlalchemy import desc
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime, UTC
import enum


# ------------------------------
# 1. 定义 Enum（增强可读性和数据一致性）
# ------------------------------
class ReportReason(enum.Enum):
    SPAM = "垃圾内容"
    PORNOGRAPHY = "色情"
    VIOLENCE = "暴力"
    INFRINGEMENT = "侵权"
    OTHER = "其他"


class ReportStatus(enum.Enum):
    PENDING = "pending"
    RESOLVED = "resolved"
    REJECTED = "rejected"


class Report(Base):
    __tablename__ = "reports"
    __table_args__ = (
        # 可选：如果需要限制同一用户对同一文章只能举报一次，加上这个
        # UniqueConstraint("user_id", "article_id", name="unique_user_article_report"),
        # 复合索引：优化高频查询 ✅ 修复此处索引语法
        Index("idx_status_created", "status", desc("created_at")),
        Index("idx_user_created", "user_id", desc("created_at")),
        {
            "comment": "文章举报表",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci"
        },
    )

    id = Column(Integer, primary_key=True, index=True, comment="举报ID")

    # ------------------------------
    # 优化：外键显式指定 ondelete 行为
    # ------------------------------
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),  # 👈 用户删除 → 举报删除
        nullable=False,
        index=True,
        comment="举报用户ID"
    )
    article_id = Column(
        Integer,
        ForeignKey("articles.id", ondelete="SET NULL"),  # 👈 文章删除 → 保留举报记录，置空 article_id
        nullable=True,
        index=True,
        comment="被举报文章ID"
    )

    # ------------------------------
    # 优化：改用 Enum 类型
    # ------------------------------
    reason = Column(
        Enum(ReportReason),
        nullable=False,
        comment="举报原因"
    )
    content = Column(Text, nullable=True, comment="补充说明")
    status = Column(
        Enum(ReportStatus),
        nullable=False,
        default=ReportStatus.PENDING,
        index=True,
        comment="处理状态"
    )

    # ------------------------------
    # 新增：处理人字段和处理时间
    # ------------------------------
    admin_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="处理人ID（管理员）"
    )
    resolved_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="处理时间"
    )
    is_deleted = Column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
        comment="是否软删除"
    )

    # 时间字段（保持不变）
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
        comment="更新时间"
    )

    # ------------------------------
    # 优化：关联关系双向绑定 + 批量加载
    # ------------------------------
    user = relationship(
        "User",
        foreign_keys="Report.user_id",  # 👈 改成字符串形式
        back_populates="reports",
        lazy="selectin"
    )
    article = relationship(
        "Article",
        back_populates="reports",
        lazy="selectin"
    )
    admin = relationship(
        "User",
        foreign_keys="Report.admin_id",  # 👈 改成字符串形式
        lazy="selectin"
    )