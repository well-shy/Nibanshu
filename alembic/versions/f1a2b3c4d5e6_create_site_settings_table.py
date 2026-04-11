"""create_site_settings_table

Revision ID: f1a2b3c4d5e6
Revises: c1d2e3f4b5a6
Create Date: 2026-04-11 12:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f1a2b3c4d5e6"
down_revision: Union[str, Sequence[str], None] = "c1d2e3f4b5a6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "site_settings",
        sa.Column("id", sa.Integer(), nullable=False, comment="主键ID"),
        sa.Column("setting_key", sa.String(length=64), nullable=False, comment="配置键"),
        sa.Column("value_bool", sa.Boolean(), nullable=False, server_default=sa.text("1"), comment="布尔值"),
        sa.Column("updated_by", sa.Integer(), nullable=True, comment="最近修改管理员ID"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, comment="创建时间"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, comment="更新时间"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("setting_key"),
        comment="站点键值开关（功能页显隐等）",
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_unicode_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(op.f("ix_site_settings_id"), "site_settings", ["id"], unique=False)
    op.create_index("idx_site_setting_key", "site_settings", ["setting_key"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_site_setting_key", table_name="site_settings")
    op.drop_index(op.f("ix_site_settings_id"), table_name="site_settings")
    op.drop_table("site_settings")
