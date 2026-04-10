from pydantic import (
    BaseModel,
    EmailStr,
    field_validator,
    computed_field,
    ConfigDict
)
from datetime import datetime
from typing import Optional


# ------------------------------
# 1. 复用的密码验证函数
# ------------------------------
def validate_password(v: str) -> str:
    if len(v) < 6:
        raise ValueError("密码至少6位")
    if len(v) > 72:
        raise ValueError("密码最长72位（bcrypt仅处理前72位）")
    return v


# ====================== 基础用户字段 ======================
class UserBase(BaseModel):
    email: EmailStr


# ====================== 用户注册 ======================
class UserCreate(UserBase):
    password: str

    @field_validator("password")
    def validate_password(cls, v):
        return validate_password(v)


# ====================== 用户登录 ======================
class UserLogin(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    def validate_password(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError("密码不能为空")
        return v


# ====================== 返回给前端的完整用户信息 ======================
class User(UserBase):
    id: int
    nickname: Optional[str] = None
    avatar: int  # 【核心修正】类型为int，对应预设头像 1–8
    bio: Optional[str] = None
    is_active: bool
    is_admin: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "email": "user@example.com",
                "nickname": "zhangsan_1234",
                "avatar": 1,
                "bio": "这是我的简介",
                "is_active": True,
                "is_admin": False,
                "created_at": "2024-01-01T00:00:00Z"
            }
        }
    )

    # 【核心修正】适配数字头像，生成前端正确的图片路径
    @computed_field(return_type=str, description="头像完整地址")
    @property
    def avatar_url(self) -> str:
        return f"/static/images/avatar-{int(self.avatar):03d}.jpg"

    # 前端显示名称
    @computed_field(return_type=str, description="前端显示名称")
    @property
    def display_name(self) -> str:
        return self.nickname if self.nickname else self.email.split("@")[0]


# ====================== 修改个人信息（核心修正） ======================
class UserUpdate(BaseModel):
    nickname: Optional[str] = None
    bio: Optional[str] = None
    avatar: Optional[int] = None  # 【关键修复】从str改为int，匹配前端/数据库

    @field_validator("nickname")
    def validate_nickname(cls, v):
        if v is not None:
            v = v.strip()
            if len(v) == 0:
                raise ValueError("昵称不能为空")
            if len(v) > 20:
                raise ValueError("昵称最多20个字符")
        return v

    @field_validator("avatar")
    def validate_avatar(cls, v):
        if v is not None and (not isinstance(v, int) or v < 1 or v > 8):
            raise ValueError("头像只能选择1-8")
        return v


# ====================== 修改密码 ======================
class UserChangePassword(BaseModel):
    old_password: str
    new_password: str
    new_password_confirm: str

    @field_validator("new_password")
    def validate_new_password(cls, v):
        return validate_password(v)

    @field_validator("new_password_confirm")
    def validate_passwords_match(cls, v, info):
        if "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("两次输入的密码不一致")
        return v


# ====================== 注销用户 ======================
class UserDelete(BaseModel):
    password: str

    @field_validator("password")
    def validate_password(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("密码不能为空")
        return v


# ====================== 个人中心 - 文章列表 ======================
class UserArticleResponse(BaseModel):
    id: int
    title: str
    cover: Optional[str] = None
    status: int
    view_count: int
    like_count: int
    collect_count: int
    created_at: datetime
    nickname: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)