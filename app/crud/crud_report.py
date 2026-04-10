from sqlalchemy.orm import Session
from sqlalchemy import select, text
from typing import Optional, List
from app.models.report_model import Report, ReportStatus, ReportReason
from app.schemas.report_schema import ReportCreate
from datetime import datetime, UTC


def report_soft_delete_enabled(db: Session) -> bool:
    """兼容老库：检测 reports.is_deleted 字段是否存在。"""
    try:
        row = db.execute(text("SHOW COLUMNS FROM reports LIKE 'is_deleted'")).first()
        return row is not None
    except Exception:
        return False


# ======================================
# 创建举报（用户提交）
# ======================================
def create_report(db: Session, report_in: ReportCreate, user_id: int) -> Report:
    # 将 schema 层枚举显式转换为 model 层枚举，避免类型不匹配导致数据库写入异常
    reason_enum = ReportReason(report_in.reason.value if hasattr(report_in.reason, "value") else str(report_in.reason))
    db_report = Report(
        user_id=user_id,
        article_id=report_in.article_id,
        reason=reason_enum,
        content=report_in.content,
        status=ReportStatus.PENDING
    )
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    return db_report


# ======================================
# 获取单条举报记录
# ======================================
def get_report(db: Session, report_id: int) -> Optional[Report]:
    stmt = select(Report).where(Report.id == report_id)
    if report_soft_delete_enabled(db):
        stmt = stmt.where(Report.is_deleted == False)
    return db.scalar(stmt)


# ======================================
# 获取所有举报（分页，按时间倒序）
# ======================================
def get_reports(db: Session, skip: int = 0, limit: int = 20) -> List[Report]:
    stmt = select(Report)
    if report_soft_delete_enabled(db):
        stmt = stmt.where(Report.is_deleted == False)
    stmt = stmt.order_by(Report.created_at.desc()).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


# ======================================
# 根据文章ID获取所有举报
# ======================================
def get_reports_by_article(db: Session, article_id: int) -> List[Report]:
    stmt = select(Report).where(Report.article_id == article_id)
    if report_soft_delete_enabled(db):
        stmt = stmt.where(Report.is_deleted == False)
    return list(db.scalars(stmt).all())


# ======================================
# 根据用户ID获取所有举报
# ======================================
def get_reports_by_user(db: Session, user_id: int) -> List[Report]:
    stmt = select(Report).where(Report.user_id == user_id)
    if report_soft_delete_enabled(db):
        stmt = stmt.where(Report.is_deleted == False)
    return list(db.scalars(stmt).all())


# ======================================
# 根据状态获取举报（分页）
# ======================================
def get_reports_by_status(
        db: Session,
        status: str,
        skip: int = 0,
        limit: int = 20
) -> List[Report]:
    stmt = select(Report).where(Report.status == status)
    if report_soft_delete_enabled(db):
        stmt = stmt.where(Report.is_deleted == False)
    stmt = stmt.order_by(Report.created_at.desc()).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


# ======================================
# 处理举报（修改状态 → 管理员专用）
# ======================================
def update_report_status(
        db: Session,
        report_id: int,
        status: str,
        admin_id: Optional[int] = None
) -> Optional[Report]:
    db_report = get_report(db, report_id)
    if not db_report:
        return None

    db_report.status = status
    if status in ("resolved", "rejected"):
        db_report.resolved_at = datetime.now(UTC)
        if admin_id is not None:
            db_report.admin_id = admin_id
    db.commit()
    db.refresh(db_report)
    return db_report


# ======================================
# 删除举报（→ 管理员专用）
# ======================================
def delete_report(db: Session, report_id: int) -> bool:
    db_report = get_report(db, report_id)
    if not db_report:
        return False

    if report_soft_delete_enabled(db):
        db_report.is_deleted = True
    else:
        db.delete(db_report)
    db.commit()
    return True