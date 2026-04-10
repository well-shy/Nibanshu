"""add_article_featured_m1

Revision ID: a1b2c3d4e5f7
Revises: f7a8b9c0d1e2
Create Date: 2026-04-08

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a1b2c3d4e5f7"
down_revision: Union[str, Sequence[str], None] = "f7a8b9c0d1e2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "articles",
        sa.Column("is_featured", sa.Boolean(), nullable=False, server_default=sa.false(), comment="是否首页精选"),
    )
    op.add_column(
        "articles",
        sa.Column("featured_at", sa.DateTime(timezone=True), nullable=True, comment="精选标记时间"),
    )
    op.create_index(op.f("ix_articles_is_featured"), "articles", ["is_featured"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_articles_is_featured"), table_name="articles")
    op.drop_column("articles", "featured_at")
    op.drop_column("articles", "is_featured")
