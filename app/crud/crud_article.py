from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, func, or_, and_, case, update
from typing import Optional, List, Tuple
from datetime import datetime, timedelta, UTC

from app.models.article_model import Article, ArticleStatus as Ms
from app.models.tag_model import article_tags_table
from app.schemas.article_schema import ArticleCreate, ArticleUpdate, ArticleStatus
from app.core.config import settings
from app.crud.crud_tag import sync_article_tags

_MISSING = object()


def _seo_keyword_tokens(raw: Optional[str]) -> set[str]:
    if not raw or not str(raw).strip():
        return set()
    s = str(raw).replace("，", ",").replace("；", ",").replace(";", ",")
    return {t.strip().lower() for t in s.split(",") if t.strip()}


def get_article(db: Session, article_id: int) -> Optional[Article]:
    stmt = select(Article).where(
        Article.id == article_id,
        Article.status != Ms.DELETED
    ).options(
        selectinload(Article.user),
        selectinload(Article.category),
        selectinload(Article.tags),
    )
    return db.scalar(stmt)


def increment_article_view_count(db: Session, article_id: int) -> Optional[int]:
    """非删除文章浏览量 +1（原子更新）。成功返回新值，未更新返回 None。"""
    stmt = (
        update(Article)
        .where(Article.id == article_id, Article.status != Ms.DELETED)
        .values(view_count=func.coalesce(Article.view_count, 0) + 1)
    )
    result = db.execute(stmt)
    if getattr(result, "rowcount", 0) == 0:
        return None
    db.commit()
    new_val = db.scalar(select(Article.view_count).where(Article.id == article_id))
    return int(new_val or 0)


def _public_article_stmt(
    category_id: Optional[int] = None,
    exclude_featured: bool = False,
    tag_id: Optional[int] = None,
):
    stmt = select(Article).where(Article.status == Ms.PUBLIC)
    if category_id is not None:
        stmt = stmt.where(Article.category_id == category_id)
    if exclude_featured:
        stmt = stmt.where(Article.is_featured.is_(False))
    if tag_id is not None:
        stmt = stmt.where(
            Article.id.in_(
                select(article_tags_table.c.article_id).where(article_tags_table.c.tag_id == tag_id)
            )
        )
    return stmt


def count_public_articles(
    db: Session,
    category_id: Optional[int] = None,
    exclude_featured: bool = False,
    tag_id: Optional[int] = None,
) -> int:
    stmt = select(func.count()).select_from(Article).where(Article.status == Ms.PUBLIC)
    if category_id is not None:
        stmt = stmt.where(Article.category_id == category_id)
    if exclude_featured:
        stmt = stmt.where(Article.is_featured.is_(False))
    if tag_id is not None:
        stmt = stmt.where(
            Article.id.in_(
                select(article_tags_table.c.article_id).where(article_tags_table.c.tag_id == tag_id)
            )
        )
    return int(db.scalar(stmt) or 0)


def get_articles(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    category_id: Optional[int] = None,
    *,
    exclude_featured: bool = False,
    prioritize_new: bool = True,
    prioritize_new_days: Optional[int] = None,
    tag_id: Optional[int] = None,
) -> List[Article]:
    stmt = _public_article_stmt(
        category_id=category_id,
        exclude_featured=exclude_featured,
        tag_id=tag_id,
    )
    stmt = stmt.options(
        selectinload(Article.user),
        selectinload(Article.category),
        selectinload(Article.tags),
    )
    if prioritize_new:
        days = prioritize_new_days if prioritize_new_days is not None else settings.M1_NEW_WINDOW_DAYS
        cutoff = datetime.now(UTC) - timedelta(days=days)
        stmt = stmt.order_by(
            case((Article.created_at >= cutoff, 0), else_=1),
            Article.created_at.desc(),
        )
    else:
        stmt = stmt.order_by(Article.created_at.desc())
    stmt = stmt.offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


def get_user_articles(
        db: Session,
        user_id: int,
        skip: int = 0,
        limit: int = 10,
        status: Optional[ArticleStatus] = None,
        category_id: Optional[int] = None
) -> List[Article]:
    stmt = select(Article).where(
        Article.user_id == user_id,
        Article.status != Ms.DELETED
    ).options(
        selectinload(Article.category),
        selectinload(Article.tags),
    ).order_by(Article.created_at.desc())

    if status is not None:
        stmt = stmt.where(Article.status == status)

    if category_id is not None:
        stmt = stmt.where(Article.category_id == category_id)

    stmt = stmt.offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


def create_article(db: Session, article_in: ArticleCreate, user_id: int) -> Article:
    db_article = Article(
        user_id=user_id,
        category_id=article_in.category_id,
        title=article_in.title,
        summary=article_in.summary,
        content=article_in.content,
        seo_keywords=article_in.seo_keywords,
        cover=article_in.cover,
        status=article_in.status or Ms.PUBLIC,
        is_featured=False,
    )
    db.add(db_article)
    db.flush()
    sync_article_tags(db, db_article, article_in.tag_slugs)
    db.commit()
    db.refresh(db_article)
    return db_article


def update_article(db: Session, db_article: Article, article_in: ArticleUpdate) -> Article:
    update_data = article_in.model_dump(exclude_unset=True)
    tag_slugs = update_data.pop("tag_slugs", _MISSING)
    for field, value in update_data.items():
        setattr(db_article, field, value)
    if tag_slugs is not _MISSING:
        sync_article_tags(db, db_article, tag_slugs)

    db.commit()
    db.refresh(db_article)
    return db_article


def delete_article(db: Session, db_article: Article) -> bool:
    db_article.status = Ms.DELETED
    db.commit()
    return True


def get_all_articles(db: Session, skip: int = 0, limit: int = 20) -> List[Article]:
    stmt = select(Article).where(
        Article.status != Ms.DELETED
    ).options(
        selectinload(Article.user),
        selectinload(Article.category),
        selectinload(Article.tags),
    ).order_by(Article.created_at.desc()).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


def delete_article_admin(db: Session, article_id: int) -> bool:
    article = get_article(db, article_id=article_id)
    if not article:
        return False
    article.status = Ms.DELETED
    db.commit()
    return True


def set_article_featured(db: Session, article_id: int, featured: bool) -> Optional[Article]:
    article = get_article(db, article_id=article_id)
    if not article:
        return None
    article.is_featured = featured
    article.featured_at = datetime.now(UTC) if featured else None
    db.commit()
    db.refresh(article)
    return article


def search_public_articles(
    db: Session,
    keyword: str,
    skip: int,
    limit: int,
    category_id: Optional[int] = None,
    sort_by: str = "latest",
) -> Tuple[List[Article], int]:
    kw_lower = keyword.strip().lower()
    stmt = select(Article).where(
        Article.status == Ms.PUBLIC,
        or_(
            func.lower(Article.title).like(f"%{kw_lower}%"),
            func.lower(Article.content).like(f"%{kw_lower}%"),
            func.lower(Article.summary).like(f"%{kw_lower}%"),
        ),
    )
    if category_id is not None:
        stmt = stmt.where(Article.category_id == category_id)

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = int(db.scalar(count_stmt) or 0)

    if sort_by == "oldest":
        stmt = stmt.order_by(Article.created_at.asc())
    else:
        stmt = stmt.order_by(Article.created_at.desc())

    stmt = stmt.options(
        selectinload(Article.user),
        selectinload(Article.category),
        selectinload(Article.tags),
    ).offset(skip).limit(limit)
    return list(db.scalars(stmt).all()), total


def _featured_ttl_cutoff() -> datetime:
    return datetime.now(UTC) - timedelta(days=settings.FEATURED_MAX_DAYS)


def get_featured_articles(
    db: Session,
    limit: int,
    category_id: Optional[int] = None,
    recent_days: int = 14,
) -> List[Article]:
    """首页精选：人工标记且在有效期内；不足时用近 recent_days 热门公开文补位。"""
    ttl = _featured_ttl_cutoff()
    stmt = select(Article).where(
        Article.status == Ms.PUBLIC,
        Article.is_featured.is_(True),
        or_(Article.featured_at.is_(None), Article.featured_at >= ttl),
    )
    if category_id is not None:
        stmt = stmt.where(Article.category_id == category_id)
    stmt = stmt.options(
        selectinload(Article.user),
        selectinload(Article.category),
        selectinload(Article.tags),
    ).order_by(
        case((Article.featured_at.is_(None), 1), else_=0),
        Article.featured_at.desc(),
        Article.created_at.desc(),
    )
    manual = list(db.scalars(stmt.limit(limit)).all())
    if len(manual) >= limit:
        return manual[:limit]

    used_ids = {a.id for a in manual}
    recent_cutoff = datetime.now(UTC) - timedelta(days=recent_days)
    fill_stmt = select(Article).where(
        Article.status == Ms.PUBLIC,
        Article.created_at >= recent_cutoff,
    )
    if used_ids:
        fill_stmt = fill_stmt.where(~Article.id.in_(used_ids))
    if category_id is not None:
        fill_stmt = fill_stmt.where(Article.category_id == category_id)
    fill_stmt = fill_stmt.options(
        selectinload(Article.user),
        selectinload(Article.category),
        selectinload(Article.tags),
    ).order_by(Article.like_count.desc(), Article.created_at.desc())
    need = limit - len(manual)
    fill = list(db.scalars(fill_stmt.limit(need)).all())
    return manual + fill


def get_related_articles(
    db: Session,
    article_id: int,
    limit: int = 4,
) -> Tuple[List[Article], List[str]]:
    base = get_article(db, article_id)
    if not base or base.status != Ms.PUBLIC:
        return [], []

    picked: List[Article] = []
    reasons: List[str] = []
    seen = {article_id}

    def add_batch(stmt, reason: str, max_n: int):
        rows = list(db.scalars(stmt.limit(max_n)).all())
        for r in rows:
            if r.id in seen:
                continue
            seen.add(r.id)
            picked.append(r)
            reasons.append(reason)
            if len(picked) >= limit:
                break

    stmt_same = (
        select(Article)
        .where(
            Article.status == Ms.PUBLIC,
            Article.id != article_id,
            Article.user_id == base.user_id,
        )
        .options(
            selectinload(Article.user),
            selectinload(Article.category),
            selectinload(Article.tags),
        )
        .order_by(
            case((Article.category_id == base.category_id, 0), else_=1),
            Article.updated_at.desc(),
            Article.id.desc(),
        )
    )
    add_batch(stmt_same, "同作者", limit)

    if len(picked) < limit and base.category_id is not None:
        stmt_cat = (
            select(Article)
            .where(
                Article.status == Ms.PUBLIC,
                ~Article.id.in_(list(seen)),
                Article.category_id == base.category_id,
            )
            .options(
                selectinload(Article.user),
                selectinload(Article.category),
                selectinload(Article.tags),
            )
            .order_by(Article.like_count.desc(), Article.created_at.desc())
        )
        add_batch(stmt_cat, "同分类", limit - len(picked))

    base_tag_ids = [t.id for t in (base.tags or [])]
    if len(picked) < limit and base_tag_ids:
        tc = func.count(article_tags_table.c.tag_id).label("tc")
        sub = (
            select(article_tags_table.c.article_id, tc)
            .where(article_tags_table.c.tag_id.in_(base_tag_ids))
            .group_by(article_tags_table.c.article_id)
            .subquery()
        )
        stmt_tag = (
            select(Article)
            .join(sub, Article.id == sub.c.article_id)
            .where(
                Article.status == Ms.PUBLIC,
                ~Article.id.in_(list(seen)),
            )
            .options(
                selectinload(Article.user),
                selectinload(Article.category),
                selectinload(Article.tags),
            )
            .order_by(sub.c.tc.desc(), Article.like_count.desc(), Article.created_at.desc())
        )
        add_batch(stmt_tag, "同标签", limit - len(picked))

    base_kw = _seo_keyword_tokens(getattr(base, "seo_keywords", None))
    if len(picked) < limit and base_kw:
        stmt_kw = (
            select(Article)
            .where(
                Article.status == Ms.PUBLIC,
                ~Article.id.in_(list(seen)),
            )
            .options(
                selectinload(Article.user),
                selectinload(Article.category),
                selectinload(Article.tags),
            )
            .order_by(Article.updated_at.desc(), Article.id.desc())
            .limit(160)
        )
        for r in db.scalars(stmt_kw).all():
            if r.id in seen:
                continue
            if base_kw & _seo_keyword_tokens(getattr(r, "seo_keywords", None)):
                seen.add(r.id)
                picked.append(r)
                reasons.append("关键词相近")
                if len(picked) >= limit:
                    break

    if len(picked) < limit:
        stmt_any = (
            select(Article)
            .where(
                Article.status == Ms.PUBLIC,
                ~Article.id.in_(list(seen)),
            )
            .options(
                selectinload(Article.user),
                selectinload(Article.category),
                selectinload(Article.tags),
            )
            .order_by(Article.like_count.desc(), Article.created_at.desc())
        )
        add_batch(stmt_any, "最新", limit - len(picked))

    return picked[:limit], reasons[:limit]


def get_public_articles_by_user(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 10,
    keyword: Optional[str] = None,
) -> List[Article]:
    stmt = select(Article).where(
        Article.user_id == user_id,
        Article.status == Ms.PUBLIC,
    )
    if keyword:
        kw = keyword.strip().lower()
        stmt = stmt.where(
            or_(
                func.lower(Article.title).like(f"%{kw}%"),
                func.lower(Article.content).like(f"%{kw}%"),
            )
        )
    stmt = stmt.options(
        selectinload(Article.user),
        selectinload(Article.category),
        selectinload(Article.tags),
    ).order_by(Article.updated_at.desc(), Article.id.desc()).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


def count_public_articles_by_user(
    db: Session,
    user_id: int,
    keyword: Optional[str] = None,
) -> int:
    stmt = select(func.count()).select_from(Article).where(
        Article.user_id == user_id,
        Article.status == Ms.PUBLIC,
    )
    if keyword:
        kw = keyword.strip().lower()
        stmt = stmt.where(
            or_(
                func.lower(Article.title).like(f"%{kw}%"),
                func.lower(Article.content).like(f"%{kw}%"),
            )
        )
    return int(db.scalar(stmt) or 0)
