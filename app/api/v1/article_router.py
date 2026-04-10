from fastapi import APIRouter, Depends, Query, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional

# 核心依赖
from app.core.config import settings
from app.core.article_view_dedupe import (
    COOKIE_MAX_AGE,
    VIEW_COOKIE_NAME,
    merge_view_cookie,
    parse_view_cookie,
    should_count_new_view,
)
from app.core.database import get_db
from app.api.v1.deps import get_current_user, get_current_user_optional
from app.crud.crud_article_view_user_dedupe import (
    record_logged_user_view_counted,
    should_skip_increment_for_logged_user,
)
from app.schemas.response_schema import success

# Schema & CRUD
from app.schemas.article_schema import ArticleCreate, Article, ArticleUpdate
from app.schemas.feedback_schema import FeedbackCreate
from app.schemas.note_schema import NoteUpsert
# 新增导入：get_article（文章详情）+ 修复后的get_user_articles
from app.crud.crud_article import (
    create_article,
    get_articles,
    count_public_articles,
    search_public_articles,
    get_featured_articles,
    get_related_articles,
    get_public_articles_by_user,
    count_public_articles_by_user,
    get_user_articles,
    get_article,
    increment_article_view_count,
    update_article,
    delete_article,
)
from app.crud.crud_feedback import (
    upsert_feedback,
    get_user_feedback,
    get_feedback_summary,
)
from app.crud.crud_note import (
    upsert_note,
    get_note_data,
)
# 文章模型
from app.models.article_model import Article as ArticleModel, ArticleStatus as ModelArticleStatus
# 用户模型
from app.models.user_model import User
from app.crud.crud_user import get_user
from app.crud.crud_tag import get_tag_by_slug

# 路由配置
router = APIRouter(
    prefix="/articles",
    tags=["文章模块"],
    responses={401: {"description": "未授权"}}
)


# ======================================
# 发布文章（登录后可发布）
# ======================================
@router.post("/", summary="发布文章")
def create_new_article(
        article_in: ArticleCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    db_article = create_article(
        db=db,
        article_in=article_in,
        user_id=current_user.id
    )
    return success(data={"id": db_article.id}, msg="文章发布成功")


# ======================================
# 获取公开文章列表（分页+分类筛选）
# ======================================
@router.get("/", summary="获取文章列表", response_model=dict)
def get_article_list(
        page: int = Query(1, ge=1, description="页码，默认1"),
        page_size: int = Query(10, ge=1, le=100, description="每页条数，默认10，最大100"),
        category_id: Optional[int] = Query(None, description="分类ID，不传则查全部"),
        exclude_featured: bool = Query(
            False,
            description="为 true 时排除首页精选文，用于「新内容」流与精选区去重",
        ),
        prioritize_new: bool = Query(
            True,
            description="为 true 时优先展示近窗口期内的新文（M1 新内容排序）",
        ),
        prioritize_new_days: Optional[int] = Query(
            None,
            ge=1,
            le=365,
            description="新内容窗口天数，不传则使用服务端配置 M1_NEW_WINDOW_DAYS",
        ),
        tag_id: Optional[int] = Query(None, description="标签 ID，与 tag_slug 二选一"),
        tag_slug: Optional[str] = Query(None, max_length=64, description="标签 slug，与 tag_id 二选一"),
        db: Session = Depends(get_db)
):
    # 计算分页
    skip = (page - 1) * page_size
    limit = page_size

    resolved_tag_id = tag_id
    if tag_slug and resolved_tag_id is None:
        t = get_tag_by_slug(db, tag_slug)
        if not t:
            return success(
                data={"list": [], "total": 0},
                msg="获取文章列表成功",
            )
        resolved_tag_id = t.id

    # 查询文章列表
    articles = get_articles(
        db,
        skip=skip,
        limit=limit,
        category_id=category_id,
        exclude_featured=exclude_featured,
        prioritize_new=prioritize_new,
        prioritize_new_days=prioritize_new_days,
        tag_id=resolved_tag_id,
    )

    total = count_public_articles(
        db,
        category_id=category_id,
        exclude_featured=exclude_featured,
        tag_id=resolved_tag_id,
    )

    # 数据序列化
    data = [Article.model_validate(article).model_dump() for article in articles]

    return success(
        data={
            "list": data,
            "total": total
        },
        msg="获取文章列表成功"
    )


@router.get("/featured", summary="获取首页精选文章", response_model=dict)
def get_home_featured_articles(
        limit: int = Query(4, ge=1, le=20, description="精选条数，默认4，最大20"),
        category_id: Optional[int] = Query(None, description="分类ID，不传则查全部"),
        db: Session = Depends(get_db)
):
    articles = get_featured_articles(
        db=db,
        limit=limit,
        category_id=category_id,
        recent_days=settings.FEATURED_RECENT_DAYS,
    )
    data = [Article.model_validate(article).model_dump() for article in articles]
    return success(data=data, msg="获取精选文章成功")


@router.get("/search", summary="搜索公开文章", response_model=dict)
def search_article_list(
        q: str = Query(..., min_length=1, max_length=100, description="搜索关键词"),
        page: int = Query(1, ge=1, description="页码，默认1"),
        page_size: int = Query(10, ge=1, le=50, description="每页条数，默认10，最大50"),
        category_id: Optional[int] = Query(None, description="分类ID，不传则查全部"),
        sort_by: str = Query("latest", description="排序：latest/oldest"),
        db: Session = Depends(get_db)
):
    normalized_sort = (sort_by or "latest").strip().lower()
    if normalized_sort not in {"latest", "oldest"}:
        normalized_sort = "latest"
    skip = (page - 1) * page_size
    articles, total = search_public_articles(
        db=db,
        keyword=q,
        skip=skip,
        limit=page_size,
        category_id=category_id,
        sort_by=normalized_sort
    )
    data = [Article.model_validate(article).model_dump() for article in articles]
    return success(
        data={
            "list": data,
            "total": total,
            "keyword": q.strip(),
            "sort_by": normalized_sort,
            "category_id": category_id
        },
        msg="搜索文章成功"
    )


@router.get("/{article_id}/related", summary="获取相关推荐", response_model=dict)
def get_article_related_list(
        article_id: int,
        limit: int = Query(4, ge=1, le=20, description="推荐条数，默认4，最大20"),
        db: Session = Depends(get_db)
):
    articles, reasons = get_related_articles(db=db, article_id=article_id, limit=limit)
    data = []
    for article, reason in zip(articles, reasons):
        row = Article.model_validate(article).model_dump()
        row["related_reason"] = reason
        data.append(row)
    return success(data=data, msg="获取相关推荐成功")


@router.post("/{article_id}/feedback", summary="提交文章轻反馈")
def submit_article_feedback(
        article_id: int,
        feedback_in: FeedbackCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    article = get_article(db, article_id=article_id)
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    upsert_feedback(
        db=db,
        user_id=current_user.id,
        article_id=article_id,
        reaction=feedback_in.reaction
    )
    return success(msg="反馈已记录")


@router.get("/{article_id}/feedback/me", summary="获取我的文章轻反馈")
def get_my_article_feedback(
        article_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    article = get_article(db, article_id=article_id)
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    reaction = get_user_feedback(db=db, user_id=current_user.id, article_id=article_id)
    return success(data={"reaction": reaction}, msg="获取反馈成功")


@router.get("/{article_id}/feedback/summary", summary="获取文章轻反馈统计")
def get_article_feedback_summary(
        article_id: int,
        db: Session = Depends(get_db)
):
    article = get_article(db, article_id=article_id)
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    data = get_feedback_summary(db=db, article_id=article_id)
    return success(data=data, msg="获取反馈统计成功")


@router.put("/{article_id}/note", summary="保存我的私有思考笔记")
def save_my_article_note(
        article_id: int,
        note_in: NoteUpsert,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    article = get_article(db, article_id=article_id)
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    upsert_note(
        db=db,
        user_id=current_user.id,
        article_id=article_id,
        content=note_in.content
    )
    return success(msg="笔记已保存")


@router.get("/{article_id}/note/me", summary="获取我的私有思考笔记")
def get_my_article_note(
        article_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    article = get_article(db, article_id=article_id)
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    data = get_note_data(db=db, user_id=current_user.id, article_id=article_id)
    return success(data=data, msg="获取笔记成功")


@router.get("/author/{user_id}", summary="获取作者信息与公开文章", response_model=dict)
def get_author_profile(
        user_id: int,
        page: int = Query(1, ge=1, description="页码"),
        page_size: int = Query(10, ge=1, le=50, description="每页数量"),
        q: Optional[str] = Query(None, min_length=1, max_length=100, description="关键词过滤"),
        db: Session = Depends(get_db)
):
    author = get_user(db, user_id=user_id)
    if not author:
        raise HTTPException(status_code=404, detail="作者不存在")

    skip = (page - 1) * page_size
    keyword = (q or "").strip() or None
    articles = get_public_articles_by_user(db=db, user_id=user_id, skip=skip, limit=page_size, keyword=keyword)
    # 代表作：作者最近更新的3篇（不受搜索词影响）
    featured_works = get_public_articles_by_user(db=db, user_id=user_id, skip=0, limit=3, keyword=None)
    total = count_public_articles_by_user(db=db, user_id=user_id, keyword=keyword)
    data = {
        "author": {
            "id": author.id,
            "email": author.email,
            "nickname": author.nickname,
            "bio": author.bio,
            "avatar": author.avatar,
        },
        "featured_works": [Article.model_validate(a).model_dump() for a in featured_works],
        "latest_articles": [Article.model_validate(a).model_dump() for a in articles],
        "total": total,
        "keyword": keyword or "",
    }
    return success(data=data, msg="获取作者信息成功")


# ======================================
# 🔥 修复完成：我的文章列表（支持分类筛选）
# ======================================
@router.get("/mine", summary="获取我的文章列表")
def get_my_articles(
        page: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, le=100),
        category_id: Optional[int] = Query(None, description="分类ID，筛选个人文章"),
        status: Optional[int] = Query(None, description="文章状态：1公开，2私有"),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    skip = (page - 1) * page_size
    limit = page_size

    status_enum = None
    if status == 1:
        status_enum = ModelArticleStatus.PUBLIC
    elif status == 2:
        status_enum = ModelArticleStatus.PRIVATE

    # 传入 category_id 到CRUD函数
    articles = get_user_articles(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        category_id=category_id,
        status=status_enum
    )

    # 统计总数时，增加分类筛选
    query = db.query(ArticleModel).filter(
        ArticleModel.user_id == current_user.id,
        ArticleModel.status != 3  # 排除已删除
    )
    if category_id:
        query = query.filter(ArticleModel.category_id == category_id)
    if status_enum is not None:
        query = query.filter(ArticleModel.status == status_enum)
    total = query.count()

    data = [Article.model_validate(article).model_dump() for article in articles]
    return success(data={"list": data, "total": total}, msg="获取我的文章成功")


# ======================================
# ✅ 新增：文章详情接口（解决500错误，公开访问）
# ======================================
@router.get("/{article_id}", summary="获取文章详情")
def get_article_detail(
    article_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    """
    获取单篇文章详情
    公开访问，无需登录，修复500报错/序列化问题
    """
    # 查询文章（已排除软删除）
    article = get_article(db, article_id=article_id)
    if not article:
        return success(msg="文章不存在", data={})

    try:
        seen = parse_view_cookie(request.cookies.get(VIEW_COOKIE_NAME))
        counted_anonymous = False

        if current_user:
            if should_skip_increment_for_logged_user(db, current_user.id, article_id):
                view_count_val = article.view_count or 0
            else:
                view_count_val = increment_article_view_count(db, article_id)
                if view_count_val is None:
                    view_count_val = article.view_count or 0
                else:
                    record_logged_user_view_counted(db, current_user.id, article_id)
        elif should_count_new_view(article_id, seen):
            view_count_val = increment_article_view_count(db, article_id)
            if view_count_val is None:
                view_count_val = article.view_count or 0
            else:
                counted_anonymous = True
        else:
            view_count_val = article.view_count or 0

        category_payload = None
        if article.category_id and article.category:
            category_payload = {
                "id": article.category.id,
                "name": article.category.name,
                "slug": article.category.slug,
            }
        # 安全序列化，避免关联对象报错
        data = {
            "id": article.id,
            "title": article.title,
            "content": article.content,
            "summary": article.summary,
            "cover": article.cover,
            "seo_keywords": article.seo_keywords,
            "category_id": article.category_id,
            "category": category_payload,
            "tags": [
                {"id": t.id, "name": t.name, "slug": t.slug}
                for t in (article.tags or [])
            ],
            "user_id": article.user_id,
            # 安全获取作者昵称
            "nickname": article.user.nickname if article.user else "佚名",
            "created_at": article.created_at.isoformat() if article.created_at else None,
            "updated_at": article.updated_at.isoformat() if article.updated_at else None,
            "view_count": view_count_val,
            "status": article.status
        }
        payload = success(data=data, msg="获取文章详情成功")
        resp = JSONResponse(content=payload)
        if counted_anonymous:
            resp.set_cookie(
                key=VIEW_COOKIE_NAME,
                value=merge_view_cookie(article_id, seen),
                max_age=COOKIE_MAX_AGE,
                path="/",
                httponly=True,
                samesite="lax",
                secure=settings.ENVIRONMENT == "production",
            )
        return resp
    except Exception as e:
        print(f"文章详情序列化异常: {e}")
        return success(msg="数据加载失败", data={})


# ======================================
# 更新文章（仅作者）
# ======================================
@router.put("/{article_id}", summary="更新文章")
def update_my_article(
    article_id: int,
    article_in: ArticleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_article = get_article(db, article_id=article_id)
    if not db_article:
        raise HTTPException(status_code=404, detail="文章不存在")
    if db_article.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权限修改该文章")

    update_article(db=db, db_article=db_article, article_in=article_in)
    return success(msg="文章更新成功")


# ======================================
# 删除文章（软删除，仅作者）
# ======================================
@router.delete("/{article_id}", summary="删除文章")
def delete_my_article(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_article = get_article(db, article_id=article_id)
    if not db_article:
        raise HTTPException(status_code=404, detail="文章不存在")
    if db_article.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权限删除该文章")

    delete_article(db=db, db_article=db_article)
    return success(msg="文章删除成功")