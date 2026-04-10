from sqlalchemy import Column, Integer, String, Boolean, Text, DateTime, Index
from datetime import datetime, UTC

from app.core.database import Base


class MonetizationSlot(Base):
    __tablename__ = "monetization_slots"
    __table_args__ = (
        Index("idx_slot_key", "slot_key"),
        {
            "comment": "商业化槽位配置表",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    id = Column(Integer, primary_key=True, index=True, comment="主键ID")
    slot_key = Column(String(80), nullable=False, unique=True, comment="槽位键")
    slot_name = Column(String(120), nullable=False, comment="槽位名称")
    page = Column(String(40), nullable=False, comment="页面标识")
    enabled = Column(Boolean, nullable=False, default=False, comment="槽位开关")
    label = Column(String(20), nullable=False, default="广告", comment="标识文案")
    placeholder_text = Column(Text, nullable=True, comment="占位文案")
    image_url = Column(String(1024), nullable=True, comment="主视觉/头图 URL")
    link_url = Column(String(1024), nullable=True, comment="点击跳转 URL")
    sort = Column(Integer, nullable=False, default=0, comment="排序")
    updated_by = Column(Integer, nullable=True, comment="最近修改管理员ID")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False, comment="创建时间")
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False, comment="更新时间")
