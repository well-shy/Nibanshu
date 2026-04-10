from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

# 核心依赖
from app.core.database import get_db
from app.api.v1.deps import get_current_user
from app.schemas.response_schema import success

# CRUD
from app.crud.crud_collect import (
    get_user_collects,
    get_user_collect_count,
    add_collect,
    delete_collect,
    is_collected
)
# 模型
from app.models.user_model import User

# 路由配置
router = APIRouter(
    prefix="/collects",
    tags=["收藏模块"],
    responses={401: {"description": "未授权"}}
)

# ======================================
# 获取我的收藏列表（分页，对齐我的文章接口）
# ======================================
@router.get("/mine", summary="获取我的收藏列表")
def get_my_collects(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    skip = (page - 1) * page_size
    limit = page_size

    # 获取收藏数据
    collects = get_user_collects(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )

    # 统计总数
    total = get_user_collect_count(db, current_user.id)

    # 格式化返回数据（与我的文章接口格式完全一致）
    data = []
    for collect in collects:
        if collect.article:
            art = collect.article
            data.append({
                "id": art.id,
                "title": art.title,
                "content": art.content,
                "summary": art.summary,
                "seo_keywords": art.seo_keywords,
                "cover": art.cover,
                "created_at": art.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "nickname": art.user.nickname if art.user else "佚名",
                "category_id": art.category_id,
            })

    return success(
        data={
            "list": data,
            "total": total
        },
        msg="获取收藏成功"
    )

# ======================================
# 添加收藏（✅ 三重防重复：前端+代码层+数据库唯一约束）
# ======================================
@router.post("/{article_id}", summary="收藏文章")
def create_collect(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 第一层防重复：代码层查询是否已收藏
    collect_record = is_collected(db, current_user.id, article_id)
    if collect_record:
        return success(msg="请勿重复收藏", data={"collected": True})

    try:
        # 执行收藏
        add_collect(db, current_user.id, article_id)
        return success(msg="收藏成功", data={"collected": True})
    except Exception as e:
        # 第二层防重复：捕获数据库唯一索引冲突（兜底并发场景）
        if "unique_user_article_collect" in str(e):
            return success(msg="请勿重复收藏", data={"collected": True})
        # 其他异常抛出
        raise HTTPException(status_code=500, detail="收藏失败，请稍后重试")

# ======================================
# 取消收藏
# ======================================
@router.delete("/{article_id}", summary="取消收藏")
def remove_collect(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    delete_collect(db, current_user.id, article_id)
    return success(msg="取消收藏成功")

# ======================================
# 新增：查询用户是否已收藏某篇文章（给详情页用）
# ======================================
@router.get("/check/{article_id}", summary="查询是否已收藏")
def check_collect_status(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    collected = is_collected(db, current_user.id, article_id) is not None
    return success(data={"collected": collected})