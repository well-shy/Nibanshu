"""公开统计接口（M7 数据源；首页可读取 M1 规则参数）。"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.crud.crud_article import count_public_articles
from app.schemas.response_schema import success

router = APIRouter()


@router.get("/summary", summary="公开统计摘要")
def public_stats_summary(db: Session = Depends(get_db)):
    total = count_public_articles(db)
    window_days = 7
    return success(
        data={
            "public_articles_total": total,
            "window_days": window_days,
            "m1_new_window_days": settings.M1_NEW_WINDOW_DAYS,
            "featured_recent_days": settings.FEATURED_RECENT_DAYS,
            "featured_max_days": settings.FEATURED_MAX_DAYS,
        },
        msg="ok",
    )
