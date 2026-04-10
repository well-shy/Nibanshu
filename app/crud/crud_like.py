# app/crud/crud_like.py
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Optional
from app.models.like_model import Like


# ======================================
# 查询：用户是否已点赞某篇文章
# ======================================
def get_like(db: Session, user_id: int, article_id: int) -> Optional[Like]:
    stmt = select(Like).where(
        Like.user_id == user_id,
        Like.article_id == article_id
    )
    return db.scalar(stmt)


# ======================================
# 操作：点赞文章（防重复点赞）
# ======================================
def like_article(db: Session, user_id: int, article_id: int) -> bool:
    # 校验是否已点赞
    if get_like(db, user_id, article_id):
        return False

    # 创建点赞记录
    like = Like(user_id=user_id, article_id=article_id)
    db.add(like)
    db.commit()
    return True


# ======================================
# 操作：取消点赞
# ======================================
def unlike_article(db: Session, user_id: int, article_id: int) -> bool:
    like = get_like(db, user_id, article_id)
    if not like:
        return False

    # 删除点赞记录
    db.delete(like)
    db.commit()
    return True