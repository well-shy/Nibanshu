from datetime import datetime, UTC

from sqlalchemy import Boolean, Column, DateTime, Index, Integer, String

from app.core.database import Base


class SiteSetting(Base):
    __tablename__ = "site_settings"
    __table_args__ = (
        Index("idx_site_setting_key", "setting_key"),
        {
            "comment": "站点键值开关（功能页显隐等）",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    id = Column(Integer, primary_key=True, index=True, comment="主键ID")
    setting_key = Column(String(64), nullable=False, unique=True, comment="配置键")
    value_bool = Column(Boolean, nullable=False, default=True, comment="布尔值")
    updated_by = Column(Integer, nullable=True, comment="最近修改管理员ID")
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
        comment="创建时间",
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
        comment="更新时间",
    )
