from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.v1.deps import get_current_user
from app.models.user_model import User
from app.crud.crud_history import *
from app.schemas.response_schema import success

router = APIRouter(
    prefix="/histories",
    tags=["浏览历史"]
)


# 1. 添加/更新浏览历史
@router.post("/{article_id}", summary="添加浏览历史")
def add_history(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    history = create_or_update_history(db, current_user.id, article_id)
    if not history:
        raise HTTPException(status_code=400, detail="添加历史失败")
    return success(msg="浏览记录已更新")


# 2. 获取我的浏览历史（分页）
@router.get("/mine", summary="获取我的浏览历史")
def get_my_histories(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    skip = (page - 1) * page_size
    histories = get_user_histories(db, current_user.id, skip, page_size)
    total = get_user_history_count(db, current_user.id)

    # 格式化返回（和收藏接口格式完全一致）
    data = []
    for history in histories:
        if history.article:
            art = history.article
            data.append({
                "history_id": history.id,
                "id": art.id,
                "title": art.title,
                "content": art.content,
                "summary": art.summary,
                "seo_keywords": art.seo_keywords,
                "cover": art.cover,
                "created_at": art.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "nickname": art.user.nickname if art.user else "佚名",
                "visited_at": history.visited_at.strftime("%Y-%m-%d %H:%M:%S"),
            })

    return success(data={
        "list": data,
        "total": total
    })


# 3. 清空所有历史（必须放在动态路由前，避免被 /{history_id} 匹配）
@router.delete("/clear", summary="清空所有浏览历史")
def clean_all_histories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    clear_all_histories(db, current_user.id)
    return success(msg="已清空所有浏览记录")


# 4. 清理失效历史（文章已删除）
@router.delete("/cleanup-deleted", summary="清理已删除文章对应的浏览历史")
def cleanup_deleted_histories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    deleted_count = cleanup_deleted_article_histories(db, current_user.id)
    return success(
        data={"deleted_count": deleted_count},
        msg=f"已清理 {deleted_count} 条失效浏览记录"
    )


# 4. 删除单条历史
@router.delete("/{history_id}", summary="删除单条浏览历史")
def remove_history(
    history_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    res = delete_history(db, history_id, current_user.id)
    if not res:
        raise HTTPException(status_code=404, detail="记录不存在")
    return success(msg="删除成功")