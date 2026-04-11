from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

# 核心依赖
from app.core.database import get_db
from app.core.security import create_access_token
from app.api.v1.deps import get_current_user
from app.schemas.response_schema import success, error

# Schema & 模型
from app.schemas.user_schema import UserCreate, UserLogin, UserChangePassword, UserDelete
from app.models.user_model import User

# CRUD 精准导入（适配最新规范）
from app.crud.crud_user import create_user, get_user_by_email, change_password, delete_user
from app.crud.crud_auth import authenticate_user

# 路由配置
router = APIRouter(
    prefix="/auth",
    tags=["认证模块"],
    responses={401: {"description": "未授权"}}
)

# ======================================
# 用户注册
# ======================================
@router.post("/register", summary="用户注册")
def register(user: UserCreate, db: Session = Depends(get_db)):
    """
    用户注册接口
    - 校验邮箱是否已注册
    - 自动生成默认昵称
    """
    db_user = get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已注册"
        )

    new_user = create_user(db=db, user_in=user)
    if not new_user:
        # 创建失败可能是唯一约束（竞态/重复邮箱）或数据库异常；再查一次邮箱
        again = get_user_by_email(db, email=user.email)
        if again:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已注册",
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="注册失败，请稍后重试",
        )
    return success(
        data={
            "id": new_user.id,
            "email": new_user.email,
            "nickname": new_user.nickname
        },
        msg="注册成功"
    )

# ======================================
# 用户登录
# ======================================
@router.post("/login", summary="用户登录")
def login(user: UserLogin, db: Session = Depends(get_db)):
    """
    用户登录接口
    - 校验邮箱+密码
    - 返回JWT令牌
    """
    db_user = authenticate_user(db, email=user.email, password=user.password)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误"
        )

    # 生成访问令牌
    token = create_access_token(subject=db_user.id)
    return success(
        data={
            "access_token": token,
            "token_type": "bearer"
        },
        msg="登录成功"
    )

# ======================================
# 获取当前登录用户信息
# ======================================
@router.get("/me", summary="获取当前用户信息")
def get_me(current_user: User = Depends(get_current_user)):
    """
    获取当前登录用户的完整信息
    - 必须登录
    """
    return success(
        data={
            "id": current_user.id,
            "email": current_user.email,
            "nickname": current_user.nickname,
            "avatar": current_user.avatar,
            "is_admin": current_user.is_admin
        },
        msg="获取成功"
    )

# ======================================
# 修改密码（核心修复）
# ======================================
@router.post("/change-password", summary="修改密码")
def change_password(
    data: UserChangePassword,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    修改当前用户密码
    - 校验旧密码
    - 必须登录
    """
    # 🔥 修复：适配最新CRUD，直接传用户对象，而非user_id
    result = change_password(db=db, db_user=current_user, data=data)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="旧密码错误"
        )
    return success(msg="密码修改成功")

# ======================================
# 注销账号（核心修复）
# ======================================
@router.post("/delete", summary="注销账号")
def delete_account(
    data: UserDelete,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    注销当前账号（软删除）
    - 校验密码
    - 必须登录
    """
    # 🔥 修复：适配最新CRUD，直接传用户对象
    result = delete_user(db=db, db_user=current_user, data=data)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="密码错误"
        )
    return success(msg="账号注销成功")

# ======================================
# 退出登录
# ======================================
@router.post("/logout", summary="退出登录")
def logout():
    """
    退出登录（前端清除Token即可）
    """
    return success(msg="退出登录成功")