from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime, UTC

from app.core.database import Base


class AdminOperationLog(Base):
    __tablename__ = "admin_operation_logs"
    __table_args__ = (
        Index("idx_admin_created", "admin_id", "created_at"),
        {
            "comment": "管理员操作日志表",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_0900_ai_ci",
        },
    )

    id = Column(Integer, primary_key=True, index=True, comment="日志ID")
    admin_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True, comment="管理员ID")
    action = Column(String(100), nullable=False, comment="操作类型")
    target_type = Column(String(50), nullable=False, comment="目标类型")
    target_id = Column(Integer, nullable=True, comment="目标ID")
    detail = Column(Text, nullable=True, comment="操作详情JSON")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False, index=True, comment="操作时间")

    admin = relationship("User", foreign_keys=[admin_id], lazy="selectin")
