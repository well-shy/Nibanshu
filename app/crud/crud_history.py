from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List
from app.models.history_model import History
from app.models.article_model import Article, ArticleStatus
from datetime import datetime, UTC


# 创建/更新浏览历史（重复则更新时间）
def create_or_update_history(db: Session, user_id: int, article_id: int):
    try:
        # 已删除文章不记录历史，避免历史页出现失效内容
        article = db.query(Article).filter(Article.id == article_id).first()
        if not article or article.status == ArticleStatus.DELETED:
            return None

        # 查询是否已存在
        history = db.query(History).filter(
            History.user_id == user_id,
            History.article_id == article_id
        ).first()

        if history:
            # 存在：更新浏览时间
            history.visited_at = datetime.now(UTC)
            db.commit()
            return history
        else:
            # 不存在：创建新记录
            history = History(
                user_id=user_id,
                article_id=article_id
            )
            db.add(history)
            db.commit()
            db.refresh(history)
            return history
    except IntegrityError:
        db.rollback()
        return None


# 获取用户浏览历史（分页，按时间倒序）
def get_user_histories(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 10
) -> List[History]:
    return (
        db.query(History)
        .join(Article, Article.id == History.article_id)
        .filter(
            History.user_id == user_id,
            Article.status != ArticleStatus.DELETED,
        )
        .order_by(History.visited_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


# 统计用户历史总数
def get_user_history_count(db: Session, user_id: int) -> int:
    return (
        db.query(History)
        .join(Article, Article.id == History.article_id)
        .filter(
            History.user_id == user_id,
            Article.status != ArticleStatus.DELETED,
        )
        .count()
    )


# 删除单条历史
def delete_history(db: Session, history_id: int, user_id: int):
    history = db.query(History).filter(
        History.id == history_id,
        History.user_id == user_id
    ).first()
    if history:
        db.delete(history)
        db.commit()
        return True
    return False


# 清空用户所有历史
def clear_all_histories(db: Session, user_id: int):
    db.query(History).filter(History.user_id == user_id).delete()
    db.commit()
    return True


def cleanup_deleted_article_histories(db: Session, user_id: int) -> int:
    """清理用户历史中已删除文章记录，返回清理条数。"""
    rows = (
        db.query(History)
        .join(Article, Article.id == History.article_id)
        .filter(
            History.user_id == user_id,
            Article.status == ArticleStatus.DELETED,
        )
        .all()
    )
    deleted_count = len(rows)
    for row in rows:
        db.delete(row)
    if deleted_count:
        db.commit()
    return deleted_count