from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

# 核心依赖
from app.core.database import get_db
from app.api.v1.deps import get_current_user
from app.schemas.response_schema import success
from app.models.user_model import User

# CRUD 精准导入
from app.crud.crud_like import like_article, unlike_article

# 路由配置
router = APIRouter(
    prefix="/likes",
    tags=["点赞模块"],
    responses={401: {"description": "未登录"}}
)

# ======================================
# 点赞文章（必须登录）
# ======================================
@router.post("/{article_id}", summary="点赞文章")
def like_article_api(
    article_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    文章点赞接口
    - 重复点赞返回 400 错误
    """
    result = like_article(
        db=db,
        user_id=current_user.id,
        article_id=article_id
    )
    if not result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已点赞该文章"
        )
    return success(msg="点赞成功")

# ======================================
# 取消点赞（必须登录）
# ======================================
@router.delete("/{article_id}", summary="取消点赞")
def unlike_article_api(
    article_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    取消文章点赞接口
    - 未点赞时返回 400 错误
    """
    result = unlike_article(
        db=db,
        user_id=current_user.id,
        article_id=article_id
    )
    if not result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="未点赞该文章"
        )
    return success(msg="取消点赞成功")