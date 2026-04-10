from typing import Optional, Dict
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.models.article_feedback_model import ArticleFeedback


VALID_REACTIONS = {"inspired", "reread", "thinking"}


def upsert_feedback(db: Session, user_id: int, article_id: int, reaction: str) -> ArticleFeedback:
    stmt = select(ArticleFeedback).where(
        ArticleFeedback.user_id == user_id,
        ArticleFeedback.article_id == article_id
    )
    row = db.scalar(stmt)
    if row is None:
        row = ArticleFeedback(user_id=user_id, article_id=article_id, reaction=reaction)
        db.add(row)
    else:
        row.reaction = reaction
    db.commit()
    db.refresh(row)
    return row


def get_user_feedback(db: Session, user_id: int, article_id: int) -> Optional[str]:
    stmt = select(ArticleFeedback.reaction).where(
        ArticleFeedback.user_id == user_id,
        ArticleFeedback.article_id == article_id
    )
    return db.scalar(stmt)


def get_feedback_summary(db: Session, article_id: int) -> Dict[str, int]:
    counts = {key: 0 for key in VALID_REACTIONS}
    stmt = (
        select(ArticleFeedback.reaction, func.count(ArticleFeedback.id))
        .where(ArticleFeedback.article_id == article_id)
        .group_by(ArticleFeedback.reaction)
    )
    rows = db.execute(stmt).all()
    total = 0
    for reaction, cnt in rows:
        if reaction in counts:
            counts[reaction] = int(cnt)
            total += int(cnt)
    counts["total"] = total
    return counts
