from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

# 核心依赖
from app.core.database import get_db
from app.api.v1.deps import get_current_user, get_current_admin  # 修复依赖路径
from app.schemas.response_schema import success  # 统一响应格式
from app.models.user_model import User

# Schema & CRUD
from app.schemas.report_schema import ReportCreate
from app.crud.crud_report import create_report, get_reports

# 路由配置
router = APIRouter(
    prefix="/reports",
    tags=["举报模块"],
    responses={401: {"description": "未登录"}, 403: {"description": "无权限"}}
)

# ======================================
# 用户提交举报（必须登录）
# ======================================
@router.post("/", summary="提交文章举报")
def create_new_report(
    report_in: ReportCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    用户提交文章举报
    - 仅登录用户可操作
    - 状态默认为 pending(待处理)
    """
    # 修复：匹配CRUD参数名 report_in
    report_data = create_report(
        db=db,
        report_in=report_in,
        user_id=current_user.id
    )
    return success(data=report_data, msg="举报提交成功，我们将尽快处理")

# ======================================
# 获取举报列表（仅管理员）
# ======================================
@router.get("/", summary="获取举报列表(管理员)")
def get_report_list(
    skip: int = 0,
    limit: int = 20,
    # 直接使用管理员依赖，更简洁规范
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    获取所有举报记录（分页）
    - 仅管理员可访问
    """
    report_list = get_reports(db=db, skip=skip, limit=limit)
    return success(data=report_list, msg="获取举报列表成功")