from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
# 统一响应体
from app.schemas.response_schema import success, error
# 用户相关 Schema
from app.schemas.user_schema import (
    UserCreate, UserLogin, UserUpdate, User,
    UserChangePassword, UserDelete
)
# 用户 CRUD
from app.crud.crud_user import (
    get_user_by_email, create_user, update_user,
    change_password, delete_user
)
# 登录依赖 / Token 工具
from app.api.v1.deps import get_current_user
from app.core.security import create_access_token, verify_password

# 路由配置
router = APIRouter(
    prefix="/user",
    tags=["用户模块"],
    responses={401: {"description": "未授权 / Token 无效"}}
)


# ======================================
# 1. 用户注册
# ======================================
@router.post("/register", summary="用户注册")
def user_register(
        user_in: UserCreate,
        db: Session = Depends(get_db)
):
    # 检查邮箱是否已注册
    user = get_user_by_email(db, email=user_in.email)
    if user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册"
        )
    # 创建用户
    new_user = create_user(db=db, user_in=user_in)
    if not new_user:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="注册失败，请重试"
        )
    return success(msg="注册成功", data={"id": new_user.id, "email": new_user.email})


# ======================================
# 2. 用户登录
# ======================================
@router.post("/login", summary="用户登录")
def user_login(
        user_in: UserLogin,
        db: Session = Depends(get_db)
):
    # 校验用户是否存在
    user = get_user_by_email(db, email=user_in.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱或密码错误"
        )
    # 校验密码
    if not verify_password(user_in.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱或密码错误"
        )
    # 生成 Token
    token = create_access_token(subject=user.id)
    return success(
        msg="登录成功",
        data={
            "token": token,
            "user": {
                "id": user.id,
                "email": user.email,
                "nickname": user.nickname,
                "avatar": user.avatar
            }
        }
    )


# ======================================
# 3. 获取当前登录用户信息（前端设置页调用）
# ======================================
# 1. 获取用户信息（GET，无冲突）
@router.get("/me", summary="获取当前用户信息")
def get_user_info(current_user: User = Depends(get_current_user)):
    return success(
        data={
            "id": current_user.id,
            "email": current_user.email,
            "nickname": current_user.nickname,
            "avatar": current_user.avatar,
            "bio": current_user.bio,
        },
        msg="获取成功"
    )

# 2. 修改用户信息（POST + 新接口 /update，彻底解决405）
# 原代码（冲突）
# @router.post("/me", summary="修改个人信息")

# 原冲突代码注释掉，替换成下面的代码
# @router.post("/me", summary="修改个人信息")

# 🔥 修复：全新独立接口，绝对不冲突
@router.put("/profile", summary="修改个人信息")
def update_user_info(
        user_data: UserUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    updated_user = update_user(db=db, db_user=current_user, user_in=user_data)
    if not updated_user:
        raise HTTPException(status_code=400, detail="参数错误")
    return success(data=updated_user, msg="修改成功")


# ======================================
# 5. 修改密码
# ======================================
@router.post("/change-password", summary="修改登录密码")
def change_user_password(
        data: UserChangePassword,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    result = change_password(db=db, db_user=current_user, data=data)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="旧密码错误，修改失败"
        )
    return success(msg="密码修改成功")


# ======================================
# 6. 注销账号（前端设置页调用）
# ======================================
@router.post("/delete", summary="注销当前账号")
def delete_user_account(
        data: UserDelete,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
    注销账号（真实删除）
    前端路径：POST /user/delete
    """
    result = delete_user(db=db, db_user=current_user, data=data)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="密码错误，注销失败"
        )
    return success(msg="账号已成功注销")