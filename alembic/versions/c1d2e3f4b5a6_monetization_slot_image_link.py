"""monetization_slot_image_link

Revision ID: c1d2e3f4b5a6
Revises: a8c9d0e1f2a3
Create Date: 2026-04-10 12:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c1d2e3f4b5a6"
down_revision: Union[str, Sequence[str], None] = "a8c9d0e1f2a3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "monetization_slots",
        sa.Column("image_url", sa.String(length=1024), nullable=True, comment="主视觉/头图 URL"),
    )
    op.add_column(
        "monetization_slots",
        sa.Column("link_url", sa.String(length=1024), nullable=True, comment="点击跳转 URL"),
    )


def downgrade() -> None:
    op.drop_column("monetization_slots", "link_url")
    op.drop_column("monetization_slots", "image_url")
