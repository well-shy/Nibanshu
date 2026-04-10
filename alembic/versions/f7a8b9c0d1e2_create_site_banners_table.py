"""create_site_banners_table

Revision ID: f7a8b9c0d1e2
Revises: e6f7a8b9c0d1
Create Date: 2026-04-07 23:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f7a8b9c0d1e2"
down_revision: Union[str, Sequence[str], None] = "e6f7a8b9c0d1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "site_banners",
        sa.Column("id", sa.Integer(), nullable=False, comment="主键ID"),
        sa.Column("banner_key", sa.String(length=80), nullable=False, comment="Banner 键"),
        sa.Column("banner_name", sa.String(length=120), nullable=False, comment="Banner 名称"),
        sa.Column("page", sa.String(length=40), nullable=False, comment="页面标识"),
        sa.Column("title", sa.String(length=120), nullable=True, comment="主标题"),
        sa.Column("subtitle", sa.String(length=255), nullable=True, comment="副标题"),
        sa.Column("image_url", sa.String(length=500), nullable=True, comment="图片链接"),
        sa.Column("link_url", sa.String(length=500), nullable=True, comment="跳转链接"),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("0"), comment="启用开关"),
        sa.Column("sort", sa.Integer(), nullable=False, server_default="0", comment="排序"),
        sa.Column("updated_by", sa.Integer(), nullable=True, comment="最近修改管理员ID"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, comment="创建时间"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, comment="更新时间"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("banner_key"),
        comment="站点 Banner 配置表",
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(op.f("ix_site_banners_id"), "site_banners", ["id"], unique=False)
    op.create_index("idx_site_banner_key", "site_banners", ["banner_key"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_site_banner_key", table_name="site_banners")
    op.drop_index(op.f("ix_site_banners_id"), table_name="site_banners")
    op.drop_table("site_banners")
