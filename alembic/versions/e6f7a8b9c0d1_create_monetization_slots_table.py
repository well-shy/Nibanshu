"""create_monetization_slots_table

Revision ID: e6f7a8b9c0d1
Revises: d5e6f7a8b9c0
Create Date: 2026-04-07 22:10:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "e6f7a8b9c0d1"
down_revision: Union[str, Sequence[str], None] = "d5e6f7a8b9c0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "monetization_slots",
        sa.Column("id", sa.Integer(), nullable=False, comment="主键ID"),
        sa.Column("slot_key", sa.String(length=80), nullable=False, comment="槽位键"),
        sa.Column("slot_name", sa.String(length=120), nullable=False, comment="槽位名称"),
        sa.Column("page", sa.String(length=40), nullable=False, comment="页面标识"),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("0"), comment="槽位开关"),
        sa.Column("label", sa.String(length=20), nullable=False, server_default="广告", comment="标识文案"),
        sa.Column("placeholder_text", sa.Text(), nullable=True, comment="占位文案"),
        sa.Column("sort", sa.Integer(), nullable=False, server_default="0", comment="排序"),
        sa.Column("updated_by", sa.Integer(), nullable=True, comment="最近修改管理员ID"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, comment="创建时间"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, comment="更新时间"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slot_key"),
        comment="商业化槽位配置表",
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(op.f("ix_monetization_slots_id"), "monetization_slots", ["id"], unique=False)
    op.create_index("idx_slot_key", "monetization_slots", ["slot_key"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_slot_key", table_name="monetization_slots")
    op.drop_index(op.f("ix_monetization_slots_id"), table_name="monetization_slots")
    op.drop_table("monetization_slots")
