from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from sqlalchemy import func
from datetime import datetime, UTC, timedelta
import json
import csv
import io

# 核心依赖
from app.core.config import settings
from app.core.database import get_db
from app.api.v1.deps import get_current_admin
from app.schemas.response_schema import success
from app.models.user_model import User
from app.models.article_model import Article
from app.models.report_model import Report, ReportStatus
from app.models.category_model import Category
from app.models.admin_log_model import AdminOperationLog

# Schema 导入
from app.schemas.category_schema import CategoryCreate, CategoryUpdate
from app.schemas.article_schema import ArticleStatus, ArticleFeaturedUpdate
from app.schemas.tag_schema import TagAdminCreate, TagAdminUpdate

# CRUD 导入
from app.crud.crud_user import get_all_users, update_user_admin, delete_user_admin
from app.crud.crud_article import get_all_articles, delete_article_admin, set_article_featured
from app.crud.crud_category import get_categories, create_category, update_category, delete_category
from app.crud.crud_report import get_reports, update_report_status, delete_report, report_soft_delete_enabled
from app.crud.crud_tag import (
    list_all_tags_admin,
    get_tag_by_id,
    create_tag_admin,
    apply_tag_update,
    count_public_articles_for_tag,
)

# 路由配置
router = APIRouter(
    prefix="/admin",
    tags=["管理员模块"],
    responses={401: {"description": "未登录"}, 403: {"description": "无管理员权限"}}
)


def log_admin_operation(
    db: Session,
    admin_id: int,
    action: str,
    target_type: str,
    target_id: Optional[int] = None,
    detail: Optional[Dict[str, Any]] = None
) -> None:
    """写入管理员操作日志（失败不影响主流程）。"""
    try:
        db_log = AdminOperationLog(
            admin_id=admin_id,
            action=action,
            target_type=target_type,
            target_id=target_id,
            detail=json.dumps(detail, ensure_ascii=False) if detail else None,
            created_at=datetime.now(UTC)
        )
        db.add(db_log)
        db.commit()
    except Exception:
        db.rollback()


@router.get("/logs", summary="获取管理员操作日志")
def admin_get_logs(
    skip: int = 0,
    limit: int = 20,
    admin_id: Optional[int] = None,
    action: Optional[str] = None,
    target_type: Optional[str] = None,
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    query = db.query(AdminOperationLog)
    if admin_id is not None:
        query = query.filter(AdminOperationLog.admin_id == admin_id)
    if action:
        query = query.filter(AdminOperationLog.action == action.strip())
    if target_type:
        query = query.filter(AdminOperationLog.target_type == target_type.strip())

    stmt = query.order_by(AdminOperationLog.created_at.desc()).offset(skip).limit(limit)
    logs = stmt.all()
    data = []
    for item in logs:
        admin_name = None
        if getattr(item, "admin", None) is not None:
            admin_name = item.admin.nickname or item.admin.email
        data.append({
            "id": item.id,
            "admin_id": item.admin_id,
            "admin_name": admin_name,
            "action": item.action,
            "target_type": item.target_type,
            "target_id": item.target_id,
            "detail": item.detail,
            "created_at": item.created_at.isoformat() if item.created_at else None
        })
    return success(data=data, msg="获取操作日志成功")


@router.get("/logs/export", summary="导出管理员操作日志CSV")
def admin_export_logs(
    admin_id: Optional[int] = None,
    action: Optional[str] = None,
    target_type: Optional[str] = None,
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    query = db.query(AdminOperationLog)
    if admin_id is not None:
        query = query.filter(AdminOperationLog.admin_id == admin_id)
    if action:
        query = query.filter(AdminOperationLog.action == action.strip())
    if target_type:
        query = query.filter(AdminOperationLog.target_type == target_type.strip())

    logs = query.order_by(AdminOperationLog.created_at.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "admin_id", "admin_name", "action", "target_type", "target_id", "detail", "created_at"])

    for item in logs:
        admin_name = None
        if getattr(item, "admin", None) is not None:
            admin_name = item.admin.nickname or item.admin.email
        writer.writerow([
            item.id,
            item.admin_id,
            admin_name or "",
            item.action or "",
            item.target_type or "",
            item.target_id or "",
            item.detail or "",
            item.created_at.isoformat() if item.created_at else "",
        ])

    csv_text = output.getvalue()
    output.close()
    filename = f"admin_logs_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        content=csv_text.encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )

# ==============================
# 1. 管理员：用户管理
# ==============================
@router.get("/users", summary="获取所有用户")
def admin_get_all_users(
    skip: int = 0,
    limit: int = 20,
    _: User = Depends(get_current_admin),  # 修复：用 _ 忽略未使用变量
    db: Session = Depends(get_db)
):
    users = get_all_users(db, skip=skip, limit=limit)
    return success(data=users, msg="获取用户列表成功")

@router.put("/user/{user_id}/admin", summary="设置用户管理员权限")
def admin_set_user_admin(
    user_id: int,
    is_admin: bool = True,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    # 防止管理员取消自己的管理员权限，避免后台无人可管
    if user_id == current_admin.id and is_admin is False:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不能取消自己的管理员权限")
    user = update_user_admin(db, user_id=user_id, is_admin=is_admin)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    log_admin_operation(
        db=db,
        admin_id=current_admin.id,
        action="set_user_admin",
        target_type="user",
        target_id=user_id,
        detail={"is_admin": is_admin}
    )
    return success(msg=f"已{('授予' if is_admin else '取消')}管理员权限")

@router.delete("/user/{user_id}", summary="删除用户")
def admin_delete_user(
    user_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    # 防止管理员误删自己账号，导致会话异常
    if user_id == current_admin.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不能删除当前管理员账号")
    res = delete_user_admin(db, user_id=user_id)
    if not res:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    log_admin_operation(
        db=db,
        admin_id=current_admin.id,
        action="delete_user",
        target_type="user",
        target_id=user_id
    )
    return success(msg="用户删除成功")

# ==============================
# 2. 管理员：文章管理
# ==============================
@router.get("/articles", summary="获取所有文章")
def admin_get_all_articles(
    skip: int = 0,
    limit: int = 20,
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    articles = get_all_articles(db, skip=skip, limit=limit)
    return success(data=articles, msg="获取文章列表成功")

@router.patch("/article/{article_id}/featured", summary="设置文章首页精选标记")
def admin_set_article_featured(
    article_id: int,
    body: ArticleFeaturedUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    article = set_article_featured(db, article_id=article_id, featured=body.featured)
    if not article:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文章不存在")
    log_admin_operation(
        db=db,
        admin_id=current_admin.id,
        action="set_article_featured",
        target_type="article",
        target_id=article_id,
        detail={"featured": body.featured},
    )
    return success(
        data={"id": article.id, "is_featured": article.is_featured, "featured_at": article.featured_at},
        msg="精选状态已更新",
    )


@router.delete("/article/{article_id}", summary="删除文章")
def admin_delete_article(
    article_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    res = delete_article_admin(db, article_id=article_id)
    if not res:
        # 后台场景下重复删除视为幂等成功，避免前端重复点击触发异常体验
        return success(msg="文章不存在或已删除")
    log_admin_operation(
        db=db,
        admin_id=current_admin.id,
        action="delete_article",
        target_type="article",
        target_id=article_id
    )
    return success(msg="文章删除成功")

# ==============================
# 3. 管理员：分类管理
# ==============================
@router.get("/categories", summary="获取分类列表")
def admin_get_categories(
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    categories = get_categories(db)
    return success(data=categories, msg="获取分类列表成功")

@router.post("/category", summary="创建分类")
def admin_create_category(
    category_in: CategoryCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    new_cate = create_category(db, category_in=category_in)
    log_admin_operation(
        db=db,
        admin_id=current_admin.id,
        action="create_category",
        target_type="category",
        target_id=getattr(new_cate, "id", None),
        detail={"name": getattr(new_cate, "name", None), "sort": getattr(new_cate, "sort", None)}
    )
    return success(data=new_cate, msg="分类创建成功")

@router.put("/category/{cate_id}", summary="修改分类")
def admin_update_category(
    cate_id: int,
    category_in: CategoryUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    updated = update_category(db, category_id=cate_id, category_in=category_in)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="分类不存在")
    log_admin_operation(
        db=db,
        admin_id=current_admin.id,
        action="update_category",
        target_type="category",
        target_id=cate_id,
        detail={"name": category_in.name, "sort": category_in.sort}
    )
    return success(data=updated, msg="分类修改成功")

@router.delete("/category/{cate_id}", summary="删除分类")
def admin_delete_category(
    cate_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    res = delete_category(db, category_id=cate_id)
    if not res:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="分类不存在")
    log_admin_operation(
        db=db,
        admin_id=current_admin.id,
        action="delete_category",
        target_type="category",
        target_id=cate_id
    )
    return success(msg="分类删除成功")

# ==============================
# 3b. 管理员：标签管理（M3）
# ==============================
@router.get("/tags", summary="获取全部标签（含禁用）")
def admin_get_tags(
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    rows = list_all_tags_admin(db)
    data = []
    for t in rows:
        data.append({
            "id": t.id,
            "name": t.name,
            "slug": t.slug,
            "sort": t.sort,
            "is_disabled": t.is_disabled,
            "public_article_count": count_public_articles_for_tag(db, t.id),
        })
    return success(data=data, msg="获取标签列表成功")


@router.post("/tag", summary="创建标签")
def admin_create_tag(
    body: TagAdminCreate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    try:
        tag = create_tag_admin(db, name=body.name, slug=body.slug, sort=body.sort)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    log_admin_operation(
        db=db,
        admin_id=current_admin.id,
        action="create_tag",
        target_type="tag",
        target_id=tag.id,
        detail={"name": tag.name, "slug": tag.slug, "sort": tag.sort},
    )
    return success(
        data={
            "id": tag.id,
            "name": tag.name,
            "slug": tag.slug,
            "sort": tag.sort,
            "is_disabled": tag.is_disabled,
        },
        msg="标签创建成功",
    )


@router.patch("/tag/{tag_id}", summary="更新标签")
def admin_update_tag(
    tag_id: int,
    body: TagAdminUpdate,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    tag = get_tag_by_id(db, tag_id=tag_id)
    if not tag:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="标签不存在")
    payload = body.model_dump(exclude_unset=True)
    if not payload:
        return success(
            data={
                "id": tag.id,
                "name": tag.name,
                "slug": tag.slug,
                "sort": tag.sort,
                "is_disabled": tag.is_disabled,
            },
            msg="无变更",
        )
    tag = apply_tag_update(
        db,
        tag,
        name=payload.get("name"),
        sort=payload.get("sort"),
        is_disabled=payload.get("is_disabled"),
    )
    log_admin_operation(
        db=db,
        admin_id=current_admin.id,
        action="update_tag",
        target_type="tag",
        target_id=tag_id,
        detail=payload,
    )
    return success(
        data={
            "id": tag.id,
            "name": tag.name,
            "slug": tag.slug,
            "sort": tag.sort,
            "is_disabled": tag.is_disabled,
        },
        msg="标签已更新",
    )


# ==============================
# 4. 管理员：举报管理
# ==============================
@router.get("/reports", summary="获取所有举报")
def admin_get_reports(
    skip: int = 0,
    limit: int = 20,
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    reports = get_reports(db, skip=skip, limit=limit)
    return success(data=reports, msg="获取举报列表成功")

@router.put("/report/{report_id}/status", summary="处理举报")
def admin_handle_report(
    report_id: int,
    report_status: str = "resolved",
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    normalized_status = (report_status or "").strip().lower()
    allowed_status = {"resolved", "rejected"}
    if normalized_status not in allowed_status:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="report_status 仅支持 resolved 或 rejected"
        )

    report = update_report_status(
        db,
        report_id=report_id,
        status=normalized_status,
        admin_id=current_admin.id
    )
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="举报不存在")
    log_admin_operation(
        db=db,
        admin_id=current_admin.id,
        action="handle_report",
        target_type="report",
        target_id=report_id,
        detail={"report_status": normalized_status}
    )
    return success(msg="举报处理成功")

@router.delete("/report/{report_id}", summary="删除举报")
def admin_delete_report(
    report_id: int,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    res = delete_report(db, report_id=report_id)
    if not res:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="举报不存在")
    log_admin_operation(
        db=db,
        admin_id=current_admin.id,
        action="delete_report",
        target_type="report",
        target_id=report_id
    )
    return success(msg="举报删除成功")

# ==============================
# 5. 管理员：数据统计
# ==============================
def _build_dashboard_metrics(db: Session) -> Dict[str, Any]:
    week_ago = datetime.now(UTC) - timedelta(days=7)

    user_count = db.query(func.count(User.id)).filter(User.is_deleted == False).scalar()
    article_count = db.query(func.count(Article.id)).filter(Article.status != ArticleStatus.DELETED).scalar()
    report_query = db.query(func.count(Report.id))
    if report_soft_delete_enabled(db):
        report_query = report_query.filter(Report.is_deleted == False)
    report_count = report_query.scalar()
    cate_count = db.query(func.count(Category.id)).filter(Category.is_deleted == False).scalar()

    public_articles_total = db.query(func.count(Article.id)).filter(Article.status == ArticleStatus.PUBLIC).scalar()
    private_articles_total = db.query(func.count(Article.id)).filter(Article.status == ArticleStatus.PRIVATE).scalar()
    deleted_articles_total = db.query(func.count(Article.id)).filter(Article.status == ArticleStatus.DELETED).scalar()
    public_articles_last_7d = db.query(func.count(Article.id)).filter(
        Article.status == ArticleStatus.PUBLIC,
        Article.created_at >= week_ago,
    ).scalar()

    report_pending_query = db.query(func.count(Report.id)).filter(Report.status == ReportStatus.PENDING)
    if report_soft_delete_enabled(db):
        report_pending_query = report_pending_query.filter(Report.is_deleted == False)
    reports_pending = report_pending_query.scalar()

    return {
        "user_count": user_count,
        "article_count": article_count,
        "report_count": report_count,
        "category_count": cate_count,
        "public_articles_total": public_articles_total,
        "private_articles_total": private_articles_total,
        "deleted_articles_total": deleted_articles_total,
        "public_articles_last_7d": public_articles_last_7d,
        "reports_pending": reports_pending,
        "stats_window_days": 7,
        "featured_recent_days": settings.FEATURED_RECENT_DAYS,
    }


@router.get("/dashboard", summary="控制台统计数据")
def admin_dashboard(
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    return success(data=_build_dashboard_metrics(db), msg="获取统计数据成功")


@router.get("/dashboard/export", summary="导出看板数据（周复盘 / M7）")
def admin_dashboard_export(
    export_format: str = Query("json", alias="format", description="json 或 csv"),
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    fmt = (export_format or "json").strip().lower()
    if fmt not in ("json", "csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="format 仅支持 json 或 csv",
        )
    payload = dict(_build_dashboard_metrics(db))
    payload["exported_at"] = datetime.now(UTC).isoformat()

    if fmt == "json":
        body = json.dumps(payload, ensure_ascii=False, indent=2)
        return Response(
            content=body.encode("utf-8"),
            media_type="application/json; charset=utf-8",
            headers={
                "Content-Disposition": 'attachment; filename="nibanshu-dashboard.json"',
            },
        )

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(list(payload.keys()))
    writer.writerow(["" if v is None else v for v in payload.values()])
    csv_bytes = ("\ufeff" + buf.getvalue()).encode("utf-8")
    return Response(
        content=csv_bytes,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="nibanshu-dashboard.csv"'},
    )