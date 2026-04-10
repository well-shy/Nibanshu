from sqlalchemy import Column, Integer, String, Boolean, DateTime, Index
from datetime import datetime, UTC

from app.core.database import Base


class SiteBanner(Base):
    __tablename__ = "site_banners"
    __table_args__ = (
        Index("idx_site_banner_key", "banner_key"),
        {
            "comment": "站点 Banner 配置表",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_unicode_ci",
        },
    )

    id = Column(Integer, primary_key=True, index=True, comment="主键ID")
    banner_key = Column(String(80), nullable=False, unique=True, comment="Banner 键")
    banner_name = Column(String(120), nullable=False, comment="Banner 名称")
    page = Column(String(40), nullable=False, comment="页面标识")
    title = Column(String(120), nullable=True, comment="主标题")
    subtitle = Column(String(255), nullable=True, comment="副标题")
    image_url = Column(String(500), nullable=True, comment="图片链接")
    link_url = Column(String(500), nullable=True, comment="跳转链接")
    enabled = Column(Boolean, nullable=False, default=False, comment="启用开关")
    sort = Column(Integer, nullable=False, default=0, comment="排序")
    updated_by = Column(Integer, nullable=True, comment="最近修改管理员ID")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False, comment="创建时间")
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False, comment="更新时间")
