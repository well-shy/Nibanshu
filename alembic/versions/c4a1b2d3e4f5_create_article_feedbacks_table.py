"""create_article_feedbacks_table

Revision ID: c4a1b2d3e4f5
Revises: b3e4a8c2d901
Create Date: 2026-04-07 21:40:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c4a1b2d3e4f5"
down_revision: Union[str, Sequence[str], None] = "b3e4a8c2d901"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "article_feedbacks",
        sa.Column("id", sa.Integer(), nullable=False, comment="主键ID"),
        sa.Column("user_id", sa.Integer(), nullable=False, comment="用户ID"),
        sa.Column("article_id", sa.Integer(), nullable=False, comment="文章ID"),
        sa.Column("reaction", sa.String(length=20), nullable=False, comment="轻反馈类型"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, comment="创建时间"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, comment="更新时间"),
        sa.ForeignKeyConstraint(["article_id"], ["articles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "article_id", name="uq_user_article_feedback"),
        comment="文章轻反馈表",
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
        mysql_engine="InnoDB",
    )
    op.create_index(op.f("ix_article_feedbacks_id"), "article_feedbacks", ["id"], unique=False)
    op.create_index(op.f("ix_article_feedbacks_user_id"), "article_feedbacks", ["user_id"], unique=False)
    op.create_index(op.f("ix_article_feedbacks_article_id"), "article_feedbacks", ["article_id"], unique=False)
    op.create_index(op.f("ix_article_feedbacks_reaction"), "article_feedbacks", ["reaction"], unique=False)
    op.create_index("idx_article_reaction", "article_feedbacks", ["article_id", "reaction"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_article_reaction", table_name="article_feedbacks")
    op.drop_index(op.f("ix_article_feedbacks_reaction"), table_name="article_feedbacks")
    op.drop_index(op.f("ix_article_feedbacks_article_id"), table_name="article_feedbacks")
    op.drop_index(op.f("ix_article_feedbacks_user_id"), table_name="article_feedbacks")
    op.drop_index(op.f("ix_article_feedbacks_id"), table_name="article_feedbacks")
    op.drop_table("article_feedbacks")
