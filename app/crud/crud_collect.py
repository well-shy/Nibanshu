from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from typing import List, Optional
from app.models.collect_model import Collect
from app.models.article_model import Article

# ======================================
# 查询：获取当前用户的收藏列表（关联文章，分页）
# ======================================
def get_user_collects(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 10
) -> List[Collect]:
    """
    获取用户收藏的文章列表
    预加载文章关联数据，避免N+1查询
    """
    stmt = select(Collect).where(
        Collect.user_id == user_id
    ).options(
        selectinload(Collect.article)
    ).order_by(Collect.created_at.desc())

    stmt = stmt.offset(skip).limit(limit)
    return list(db.scalars(stmt).all())

# ======================================
# 查询：统计用户收藏总数量
# ======================================
def get_user_collect_count(db: Session, user_id: int) -> int:
    return db.query(Collect).filter(Collect.user_id == user_id).count()

# ======================================
# 查询：判断用户是否已收藏某篇文章
# ======================================
def is_collected(db: Session, user_id: int, article_id: int) -> Optional[Collect]:
    """
    防重复核心：查询是否已存在收藏记录
    """
    return db.query(Collect).filter(
        Collect.user_id == user_id,
        Collect.article_id == article_id
    ).first()

# ======================================
# 创建：添加收藏记录
# ======================================
def add_collect(db: Session, user_id: int, article_id: int) -> Collect:
    collect = Collect(
        user_id=user_id,
        article_id=article_id
    )
    db.add(collect)
    db.commit()
    db.refresh(collect)
    return collect

# ======================================
# 删除：取消收藏
# ======================================
def delete_collect(db: Session, user_id: int, article_id: int) -> bool:
    collect = is_collected(db, user_id, article_id)
    if not collect:
        return False
    db.delete(collect)
    db.commit()
    return True