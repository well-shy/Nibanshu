from sqlalchemy import Column, Integer, String, Boolean, DateTime, Index
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime, UTC


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        {
            "comment": "用户表",
            "mysql_engine": "InnoDB",
            "mysql_charset": "utf8mb4",
            "mysql_collate": "utf8mb4_0900_ai_ci"
        }
    )

    id = Column(Integer, primary_key=True, index=True, comment="用户ID")

    # ------------------------------
    # 登录核心
    # ------------------------------
    email = Column(String(255), unique=True, nullable=False, comment="邮箱（登录账号）")
    # 🔥 加回：数据库存在的字段
    username = Column(String(50), unique=True, nullable=True, comment="用户名")
    hashed_password = Column(String(255), nullable=False, comment="加密密码（bcrypt生成）")
    is_verified = Column(Boolean, default=False, comment="邮箱是否验证")

    # ------------------------------
    # 个人信息
    # ------------------------------
    nickname = Column(String(100), nullable=True, index=True, comment="昵称")
    bio = Column(String(500), nullable=True, comment="个人简介")
    avatar = Column(Integer, default=1, comment="头像")

    # ------------------------------
    # 状态权限
    # ------------------------------
    is_active = Column(Boolean, default=True, index=True, comment="账号是否正常")
    # 🔥 加回：数据库存在的软删除字段
    is_deleted = Column(Boolean, default=False, index=True, comment="软删除")
    is_admin = Column(Boolean, default=False, index=True, comment="是否管理员")

    # ------------------------------
    # 时间字段
    # ------------------------------
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        comment="创建时间",
        index=True
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        comment="更新时间",
    )
    # 🔥 加回：数据库存在的字段
    last_login_at = Column(DateTime(timezone=True), nullable=True, comment="最后登录时间")

    # ------------------------------
    # 关联关系
    # ------------------------------
    articles = relationship("Article", back_populates="user", cascade="all, delete-orphan")
    likes = relationship("Like", back_populates="user", cascade="all, delete-orphan")
    collects = relationship("Collect", back_populates="user", cascade="all, delete-orphan")
    histories = relationship("History", back_populates="user", cascade="all, delete-orphan")
    reports = relationship("Report", foreign_keys="Report.user_id", back_populates="user", cascade="all, delete-orphan")

    # ------------------------------
    # 前端友好属性
    # ------------------------------
    @property
    def avatar_url(self):
        """
        历史兼容：此处曾混用「路径」与「数字」；接口请以 Pydantic User.avatar_url 为准（avatar-001…008）。
        """
        if not self.avatar:
            return "/static/images/avatar-001.jpg"  # 默认头像1
        return self.avatar

    @property
    def display_name(self):
        if self.nickname:
            return self.nickname
        return self.email.split("@")[0]