"""create_article_notes_table

Revision ID: d5e6f7a8b9c0
Revises: c4a1b2d3e4f5
Create Date: 2026-04-07 22:00:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d5e6f7a8b9c0"
down_revision: Union[str, Sequence[str], None] = "c4a1b2d3e4f5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "article_notes",
        sa.Column("id", sa.Integer(), nullable=False, comment="主键ID"),
        sa.Column("user_id", sa.Integer(), nullable=False, comment="用户ID"),
        sa.Column("article_id", sa.Integer(), nullable=False, comment="文章ID"),
        sa.Column("content", sa.Text(), nullable=False, comment="思考笔记内容"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, comment="创建时间"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, comment="更新时间"),
        sa.ForeignKeyConstraint(["article_id"], ["articles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "article_id", name="uq_user_article_note"),
        comment="文章私有思考笔记表",
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_unicode_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(op.f("ix_article_notes_id"), "article_notes", ["id"], unique=False)
    op.create_index(op.f("ix_article_notes_user_id"), "article_notes", ["user_id"], unique=False)
    op.create_index(op.f("ix_article_notes_article_id"), "article_notes", ["article_id"], unique=False)
    op.create_index("idx_user_updated", "article_notes", ["user_id", "updated_at"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_user_updated", table_name="article_notes")
    op.drop_index(op.f("ix_article_notes_article_id"), table_name="article_notes")
    op.drop_index(op.f("ix_article_notes_user_id"), table_name="article_notes")
    op.drop_index(op.f("ix_article_notes_id"), table_name="article_notes")
    op.drop_table("article_notes")
