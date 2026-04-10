from typing import Optional, Dict
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.article_note_model import ArticleNote


def upsert_note(db: Session, user_id: int, article_id: int, content: str) -> ArticleNote:
    stmt = select(ArticleNote).where(
        ArticleNote.user_id == user_id,
        ArticleNote.article_id == article_id
    )
    row = db.scalar(stmt)
    if row is None:
        row = ArticleNote(user_id=user_id, article_id=article_id, content=content)
        db.add(row)
    else:
        row.content = content
    db.commit()
    db.refresh(row)
    return row


def get_note(db: Session, user_id: int, article_id: int) -> Optional[ArticleNote]:
    stmt = select(ArticleNote).where(
        ArticleNote.user_id == user_id,
        ArticleNote.article_id == article_id
    )
    return db.scalar(stmt)


def get_note_data(db: Session, user_id: int, article_id: int) -> Dict[str, Optional[str]]:
    row = get_note(db=db, user_id=user_id, article_id=article_id)
    if row is None:
        return {"content": None, "updated_at": None}
    return {
        "content": row.content,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None
    }
