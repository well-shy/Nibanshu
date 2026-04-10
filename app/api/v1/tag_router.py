from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.crud.crud_tag import list_public_tags, get_tag_by_slug, count_public_articles_for_tag
from app.schemas.response_schema import success
from app.schemas.tag_schema import TagPublic

router = APIRouter(prefix="/tags", tags=["标签模块"])


@router.get("/", summary="公开标签列表")
def read_tags(db: Session = Depends(get_db)):
    rows = list_public_tags(db)
    data = [TagPublic.model_validate(t).model_dump() for t in rows]
    return success(data=data, msg="获取标签列表成功")


@router.get("/by-slug/{slug}", summary="按 slug 获取标签")
def read_tag_by_slug(slug: str, db: Session = Depends(get_db)):
    tag = get_tag_by_slug(db, slug=slug)
    if not tag:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="标签不存在")
    payload = TagPublic.model_validate(tag).model_dump()
    payload["public_article_count"] = count_public_articles_for_tag(db, tag.id)
    return success(data=payload, msg="获取标签成功")
