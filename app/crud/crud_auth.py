# app/crud/crud_auth.py
from sqlalchemy.orm import Session
from app.models.user_model import User
from app.core.security import verify_password


# ======================================
# 登录：邮箱 + 密码 验证
# ======================================
def authenticate_user(db: Session, email: str, password: str):
    """
    登录专用：验证邮箱和密码
    自动排除【软删除 / 未激活】的用户
    """
    user = db.query(User).filter(
        User.email == email,
        User.is_deleted == False,  # 👈 必须加：排除已注销用户
        User.is_active == True     # 👈 必须加：排除被禁用用户
    ).first()

    if not user:
        return None

    # 验证密码
    if not verify_password(password, user.hashed_password):
        return None

    return user


# ======================================
# 判断是否管理员
# ======================================
def is_admin(user: User) -> bool:
    """判断当前用户是否为管理员"""
    return user.is_admin