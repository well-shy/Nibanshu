"""登录用户文章阅读量去重（时间窗口与 app.core.article_view_dedupe.VIEW_DEDUPE_SECONDS 一致）。"""
from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.article_view_dedupe import VIEW_DEDUPE_SECONDS
from app.models.article_view_user_dedupe_model import ArticleViewUserDedupe


def _to_utc_aware(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt


def should_skip_increment_for_logged_user(
    db: Session, user_id: int, article_id: int
) -> bool:
    row = db.scalar(
        select(ArticleViewUserDedupe).where(
            ArticleViewUserDedupe.user_id == user_id,
            ArticleViewUserDedupe.article_id == article_id,
        )
    )
    if row is None:
        return False
    now = datetime.now(UTC)
    last = _to_utc_aware(row.last_counted_at)
    return (now - last).total_seconds() < VIEW_DEDUPE_SECONDS


def record_logged_user_view_counted(db: Session, user_id: int, article_id: int) -> None:
    now = datetime.now(UTC)
    row = db.scalar(
        select(ArticleViewUserDedupe).where(
            ArticleViewUserDedupe.user_id == user_id,
            ArticleViewUserDedupe.article_id == article_id,
        )
    )
    if row is None:
        db.add(
            ArticleViewUserDedupe(
                user_id=user_id,
                article_id=article_id,
                last_counted_at=now,
            )
        )
    else:
        row.last_counted_at = now
    db.commit()
