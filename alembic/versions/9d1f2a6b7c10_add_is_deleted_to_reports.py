"""add_is_deleted_to_reports

Revision ID: 9d1f2a6b7c10
Revises: fbd2c154e78e
Create Date: 2026-04-07 18:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "9d1f2a6b7c10"
down_revision: Union[str, Sequence[str], None] = "fbd2c154e78e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "reports",
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.false(), comment="是否软删除")
    )
    op.create_index(op.f("ix_reports_is_deleted"), "reports", ["is_deleted"], unique=False)
    op.alter_column("reports", "is_deleted", server_default=None)


def downgrade() -> None:
    op.drop_index(op.f("ix_reports_is_deleted"), table_name="reports")
    op.drop_column("reports", "is_deleted")
