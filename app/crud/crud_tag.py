# app/crud/crud_tag.py
from __future__ import annotations

import re
from typing import List, Optional, TYPE_CHECKING

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.tag_model import Tag, article_tags_table
from app.models.article_model import Article, ArticleStatus as Ms

if TYPE_CHECKING:
    from app.models.article_model import Article as ArticleModel


def normalize_tag_slug(raw: str) -> str:
    s = (raw or "").strip().lower()
    s = re.sub(r"[\s_]+", "-", s)
    s = re.sub(r"[^a-z0-9\u4e00-\u9fff-]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    if not s:
        raise ValueError("标签 slug 无效")
    return s[:64]


def list_public_tags(db: Session) -> List[Tag]:
    stmt = (
        select(Tag)
        .where(Tag.is_disabled.is_(False))
        .order_by(Tag.sort.asc(), Tag.id.asc())
    )
    return list(db.scalars(stmt).all())


def get_tag_by_slug(db: Session, slug: str) -> Optional[Tag]:
    try:
        key = normalize_tag_slug(slug)
    except ValueError:
        return None
    return db.scalar(select(Tag).where(Tag.slug == key, Tag.is_disabled.is_(False)))


def get_or_create_tags_by_slugs(db: Session, slugs: List[str]) -> List[Tag]:
    tags: List[Tag] = []
    seen_slug: set[str] = set()
    max_n = settings.M3_MAX_TAGS_PER_ARTICLE
    for raw in slugs:
        if len(tags) >= max_n:
            break
        try:
            key = normalize_tag_slug(raw)
        except ValueError:
            continue
        if key in seen_slug:
            continue
        seen_slug.add(key)
        row = db.scalar(select(Tag).where(Tag.slug == key))
        if row:
            if row.is_disabled:
                continue
            tags.append(row)
        else:
            t = Tag(name=key, slug=key, sort=0, is_disabled=False)
            db.add(t)
            db.flush()
            tags.append(t)
    return tags


def sync_article_tags(db: Session, article: "ArticleModel", slugs: Optional[List[str]]) -> None:
    if slugs is None:
        return
    if not slugs:
        article.tags = []
        return
    tags = get_or_create_tags_by_slugs(db, slugs)
    article.tags = tags


def count_public_articles_for_tag(db: Session, tag_id: int) -> int:
    stmt = (
        select(func.count())
        .select_from(article_tags_table)
        .join(Article, Article.id == article_tags_table.c.article_id)
        .where(
            article_tags_table.c.tag_id == tag_id,
            Article.status == Ms.PUBLIC,
        )
    )
    return int(db.scalar(stmt) or 0)


def get_tag_by_id(db: Session, tag_id: int) -> Optional[Tag]:
    return db.scalar(select(Tag).where(Tag.id == tag_id))


def list_all_tags_admin(db: Session) -> List[Tag]:
    stmt = select(Tag).order_by(Tag.sort.asc(), Tag.id.asc())
    return list(db.scalars(stmt).all())


def create_tag_admin(db: Session, name: str, slug: Optional[str], sort: int = 0) -> Tag:
    key = normalize_tag_slug(slug if (slug or "").strip() else name)
    dup = db.scalar(select(Tag.id).where(Tag.slug == key))
    if dup is not None:
        raise ValueError("slug 已存在")
    t = Tag(name=name.strip()[:64], slug=key, sort=sort, is_disabled=False)
    db.add(t)
    db.commit()
    db.refresh(t)
    return t


def apply_tag_update(
    db: Session,
    tag: Tag,
    *,
    name: Optional[str] = None,
    sort: Optional[int] = None,
    is_disabled: Optional[bool] = None,
) -> Tag:
    changed = False
    if name is not None:
        tag.name = name.strip()[:64]
        changed = True
    if sort is not None:
        tag.sort = sort
        changed = True
    if is_disabled is not None:
        tag.is_disabled = is_disabled
        changed = True
    if changed:
        db.commit()
        db.refresh(tag)
    return tag
