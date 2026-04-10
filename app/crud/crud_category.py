# app/crud/crud_category.py
from sqlalchemy.orm import Session
from sqlalchemy import select  # 2.0 官方写法
from typing import Optional, List
from app.models.category_model import Category
from app.schemas.category_schema import CategoryCreate, CategoryUpdate


# ======================================
# 查询：单个分类（无类型报错）
# ======================================
def get_category(db: Session, category_id: int) -> Optional[Category]:
    stmt = select(Category).where(
        Category.id == category_id,
        Category.is_deleted == False
    )
    return db.scalar(stmt)


def get_category_by_slug(db: Session, slug: str) -> Optional[Category]:
    text = (slug or "").strip()
    if not text:
        return None
    stmt = select(Category).where(
        Category.slug == text,
        Category.is_deleted == False
    )
    return db.scalar(stmt)


# ======================================
# 查询：分类列表（完美类型匹配，无报错）
# ======================================
def get_categories(db: Session) -> List[Category]:
    stmt = select(Category).where(
        Category.is_deleted == False
    ).order_by(Category.sort.asc())
    # 👇 2.0 写法，类型自动正确，无任何报错
    return list(db.scalars(stmt).all())


# ======================================
# 创建分类
# ======================================
def create_category(db: Session, category_in: CategoryCreate) -> Category:
    db_category = Category(**category_in.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category


# ======================================
# 更新分类
# ======================================
def update_category(
    db: Session,
    category_id: int,
    category_in: CategoryUpdate
) -> Optional[Category]:
    db_category = get_category(db, category_id)
    if not db_category:
        return None

    update_data = category_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_category, key, value)

    db.commit()
    db.refresh(db_category)
    return db_category


# ======================================
# 软删除分类
# ======================================
def delete_category(db: Session, category_id: int) -> bool:
    db_category = get_category(db, category_id)
    if not db_category:
        return False

    db_category.is_deleted = True
    db.commit()
    return True