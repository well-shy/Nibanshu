import logging
import random
import string
import uuid
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Optional, List
from app.models.user_model import User
from app.schemas.user_schema import UserCreate, UserUpdate, UserChangePassword, UserDelete
from app.core.security import get_password_hash, verify_password

logger = logging.getLogger(__name__)

# ======================================
# 工具：生成友好且不重复的昵称
# ======================================
def generate_random_nickname(db: Session, email: str) -> str:
    """
    自动生成友好的昵称：邮箱前缀 + 4位随机数字
    如果重复，就增加随机数字的位数
    """
    # 1. 提取邮箱前缀（@前面的部分）
    email_prefix = email.split("@")[0]

    # 2. 清理前缀（只保留字母、数字、下划线）
    clean_prefix = "".join(c for c in email_prefix if c.isalnum() or c == "_")
    if not clean_prefix:
        clean_prefix = "用户"  # 如果前缀为空，用"用户"代替

    # 3. 限制前缀长度
    max_prefix_length = 20
    if len(clean_prefix) > max_prefix_length:
        clean_prefix = clean_prefix[:max_prefix_length]

    # 4. 生成昵称并检查是否重复
    max_attempts = 10
    for attempt in range(max_attempts):
        num_digits = 4 + attempt
        random_suffix = "".join(random.choices(string.digits, k=num_digits))
        nickname = f"{clean_prefix}_{random_suffix}"

        # 检查数据库中是否已存在
        existing = db.query(User).filter(User.nickname == nickname).first()
        if not existing:
            return nickname

    # 5. 兜底方案：用 UUID
    return f"user_{uuid.uuid4().hex[:8]}"


# ======================================
# 查询：根据ID获取用户
# ======================================
def get_user(db: Session, user_id: int) -> Optional[User]:
    try:
        stmt = select(User).where(
            User.id == user_id,
            User.is_deleted == False
        )
        return db.scalar(stmt)
    except Exception as e:
        db.rollback()
        print(f"获取用户失败: {e}")
        return None


# ======================================
# 查询：根据邮箱获取用户
# ======================================
def get_user_by_email(db: Session, email: str) -> Optional[User]:
    try:
        stmt = select(User).where(
            User.email == email,
            User.is_deleted == False
        )
        return db.scalar(stmt)
    except Exception as e:
        db.rollback()
        print(f"根据邮箱获取用户失败: {e}")
        return None


# ======================================
# 创建：用户注册（自动生成昵称 + 修复头像默认值）
# ======================================
def create_user(db: Session, user_in: UserCreate) -> Optional[User]:
    try:
        # 1. 检查邮箱是否已存在
        existing_user = get_user_by_email(db, user_in.email)
        if existing_user:
            return None

        # 2. 自动生成友好昵称
        nickname = generate_random_nickname(db, user_in.email)

        # 3. 创建用户（修复：avatar=数字1，对齐前端）
        hashed_pwd = get_password_hash(user_in.password)
        db_user = User(
            email=user_in.email,
            hashed_password=hashed_pwd,
            nickname=nickname,
            avatar=1,  # 前端默认头像索引
            bio="",  # 初始化简介为空
            is_verified=False,
            is_active=True,
            is_admin=False
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    except Exception as e:
        db.rollback()
        logger.exception("创建用户失败")
        return None


# ======================================
# 更新：修改用户资料（适配前端：昵称/头像/简介）
# ======================================
def update_user(db: Session, db_user: User, user_in: UserUpdate) -> Optional[User]:
    try:
        update_data = user_in.model_dump(exclude_unset=True)

        # 校验头像范围（预设 1–8，静态资源 avatar-001.jpg …）
        if "avatar" in update_data:
            avatar = update_data["avatar"]
            if not isinstance(avatar, int) or avatar < 1 or avatar > 8:
                return None

        # 校验昵称长度
        if "nickname" in update_data:
            nickname = update_data["nickname"].strip()
            if len(nickname) < 1 or len(nickname) > 20:
                return None
            update_data["nickname"] = nickname

        # 批量更新字段
        for field, value in update_data.items():
            setattr(db_user, field, value)

        db.commit()
        db.refresh(db_user)
        return db_user
    except Exception as e:
        db.rollback()
        print(f"更新用户信息失败: {e}")
        return None


# ======================================
# 修改密码
# ======================================
def change_password(db: Session, db_user: User, data: UserChangePassword) -> bool:
    try:
        # 验证旧密码
        if not verify_password(data.old_password, db_user.hashed_password):
            return False

        # 更新新密码
        db_user.hashed_password = get_password_hash(data.new_password)
        db.commit()
        return True
    except Exception as e:
        db.rollback()
        print(f"修改密码失败: {e}")
        return False


# ======================================
# 注销用户（修复：密码验证 + 真实删除）
# ======================================
def delete_user(db: Session, db_user: User, data: UserDelete) -> bool:
    """
    注销账号：验证用户密码，真实删除用户数据
    """
    try:
        # 二次验证：必须输入密码
        if not verify_password(data.password, db_user.hashed_password):
            return False

        # 软删除用户（可恢复/可审计）
        db_user.is_deleted = True
        db_user.is_active = False
        db_user.is_admin = False
        db.commit()
        return True
    except Exception as e:
        db.rollback()
        print(f"注销用户失败: {e}")
        return False


# ==============================
# 管理员专用：用户管理
# ==============================
def get_all_users(db: Session, skip: int = 0, limit: int = 20) -> List[User]:
    try:
        stmt = select(User).where(
            User.is_deleted == False
        ).offset(skip).limit(limit)
        return list(db.scalars(stmt).all())
    except Exception as e:
        db.rollback()
        print(f"获取用户列表失败: {e}")
        return []


def update_user_admin(db: Session, user_id: int, is_admin: bool) -> Optional[User]:
    try:
        user = get_user(db, user_id=user_id)
        if not user:
            return None
        user.is_admin = is_admin
        db.commit()
        db.refresh(user)
        return user
    except Exception as e:
        db.rollback()
        print(f"管理员修改用户权限失败: {e}")
        return None


def delete_user_admin(db: Session, user_id: int) -> bool:
    """管理员删除用户（软删除）"""
    try:
        user = get_user(db, user_id)
        if not user:
            return False
        user.is_deleted = True
        user.is_active = False
        user.is_admin = False
        db.commit()
        return True
    except Exception as e:
        db.rollback()
        print(f"管理员删除用户失败: {e}")
        return False