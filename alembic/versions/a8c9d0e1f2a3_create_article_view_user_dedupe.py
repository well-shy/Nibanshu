"""create_article_view_user_dedupe

Revision ID: a8c9d0e1f2a3
Revises: b2c3d4e5f6a8
Create Date: 2026-04-09 14:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a8c9d0e1f2a3"
down_revision: Union[str, Sequence[str], None] = "b2c3d4e5f6a8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "article_view_user_dedupe",
        sa.Column("id", sa.Integer(), nullable=False, comment="主键"),
        sa.Column("user_id", sa.Integer(), nullable=False, comment="用户ID"),
        sa.Column("article_id", sa.Integer(), nullable=False, comment="文章ID"),
        sa.Column(
            "last_counted_at",
            sa.DateTime(timezone=True),
            nullable=False,
            comment="上次因该用户访问而执行 view_count+1 的时间",
        ),
        sa.ForeignKeyConstraint(["article_id"], ["articles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "article_id", name="uq_article_view_user_dedupe"),
        comment="登录用户文章阅读量去重",
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(
        op.f("ix_article_view_user_dedupe_id"),
        "article_view_user_dedupe",
        ["id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_article_view_user_dedupe_user_id"),
        "article_view_user_dedupe",
        ["user_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_article_view_user_dedupe_article_id"),
        "article_view_user_dedupe",
        ["article_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_article_view_user_dedupe_article_id"), table_name="article_view_user_dedupe")
    op.drop_index(op.f("ix_article_view_user_dedupe_user_id"), table_name="article_view_user_dedupe")
    op.drop_index(op.f("ix_article_view_user_dedupe_id"), table_name="article_view_user_dedupe")
    op.drop_table("article_view_user_dedupe")
