"""create_admin_operation_logs_table

Revision ID: b3e4a8c2d901
Revises: 9d1f2a6b7c10
Create Date: 2026-04-07 18:20:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "b3e4a8c2d901"
down_revision: Union[str, Sequence[str], None] = "9d1f2a6b7c10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "admin_operation_logs",
        sa.Column("id", sa.Integer(), nullable=False, comment="日志ID"),
        sa.Column("admin_id", sa.Integer(), nullable=True, comment="管理员ID"),
        sa.Column("action", sa.String(length=100), nullable=False, comment="操作类型"),
        sa.Column("target_type", sa.String(length=50), nullable=False, comment="目标类型"),
        sa.Column("target_id", sa.Integer(), nullable=True, comment="目标ID"),
        sa.Column("detail", sa.Text(), nullable=True, comment="操作详情JSON"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, comment="操作时间"),
        sa.ForeignKeyConstraint(["admin_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        comment="管理员操作日志表",
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(op.f("ix_admin_operation_logs_admin_id"), "admin_operation_logs", ["admin_id"], unique=False)
    op.create_index(op.f("ix_admin_operation_logs_created_at"), "admin_operation_logs", ["created_at"], unique=False)
    op.create_index(op.f("ix_admin_operation_logs_id"), "admin_operation_logs", ["id"], unique=False)
    op.create_index("idx_admin_created", "admin_operation_logs", ["admin_id", "created_at"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_admin_created", table_name="admin_operation_logs")
    op.drop_index(op.f("ix_admin_operation_logs_id"), table_name="admin_operation_logs")
    op.drop_index(op.f("ix_admin_operation_logs_created_at"), table_name="admin_operation_logs")
    op.drop_index(op.f("ix_admin_operation_logs_admin_id"), table_name="admin_operation_logs")
    op.drop_table("admin_operation_logs")
