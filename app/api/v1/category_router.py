from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

# 核心依赖
from app.core.database import get_db
from app.api.v1.deps import get_current_admin
from app.schemas.response_schema import success
from app.models.user_model import User

# Schema & CRUD
from app.schemas.category_schema import CategoryCreate, CategoryUpdate, Category
from app.crud.crud_category import (
    get_categories,
    get_category,
    get_category_by_slug,
    create_category,
    update_category,
    delete_category
)

# 路由配置
router = APIRouter(
    prefix="/categories",
    tags=["分类模块"]
)

# ======================================
# 公开接口：获取全部分类
# ======================================
@router.get("/", summary="获取全部分类")
def read_categories(
    db: Session = Depends(get_db)
):
    """获取所有有效分类（按排序号正序）"""
    categories = get_categories(db)
    return success(data=categories, msg="获取分类列表成功")


@router.get("/tags", summary="获取标签列表（兼容分类）")
def read_tags(
    db: Session = Depends(get_db)
):
    """
    兼容入口：仍返回分类列表，供旧前端使用。
    独立标签请用 GET /api/v1/tags/。
    """
    categories = get_categories(db)
    data = []
    for c in categories:
        data.append({
            "id": c.id,
            "name": c.name,
            "slug": c.slug,
            "sort": c.sort,
        })
    return success(data=data, msg="获取标签列表成功")

# ======================================
# 公开接口：按 slug 获取分类（主题聚合页）
# ======================================
@router.get("/by-slug/{slug}", summary="按 slug 获取分类")
def read_category_by_slug(
        slug: str,
        db: Session = Depends(get_db)
):
    category = get_category_by_slug(db, slug=slug)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在"
        )
    return success(data=category, msg="获取分类成功")


# ======================================
# 公开接口：获取单个分类
# ======================================
@router.get("/{category_id}", summary="获取单个分类详情")
def read_category(
        category_id: int,
        db: Session = Depends(get_db)
):
    """根据ID获取单个分类信息"""
    category = get_category(db, category_id=category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在"
        )
    return success(data=category, msg="获取分类成功")

# ======================================
# 管理员接口：创建分类
# ======================================
@router.post("/", summary="创建分类")
def create_new_category(
    category_in: CategoryCreate,
    db: Session = Depends(get_db),
    # 仅管理员可创建
    admin: User = Depends(get_current_admin)
):
    new_category = create_category(db=db, category_in=category_in)
    return success(data=new_category, msg="分类创建成功")

# ======================================
# 管理员接口：更新分类
# ======================================
@router.put("/{category_id}", summary="更新分类")
def update_exist_category(
    category_id: int,
    category_in: CategoryUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    updated_category = update_category(db=db, category_id=category_id, category_in=category_in)
    if not updated_category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在"
        )
    return success(data=updated_category, msg="分类更新成功")

# ======================================
# 管理员接口：删除分类（软删除）
# ======================================
@router.delete("/{category_id}", summary="删除分类")
def remove_category(
    category_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    result = delete_category(db=db, category_id=category_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在"
        )
    return success(msg="分类删除成功")