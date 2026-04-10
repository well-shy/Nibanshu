from jose import JWTError, jwt
from datetime import datetime, timedelta, UTC
from typing import Optional, Tuple
from passlib.context import CryptContext
from app.core.config import settings

# ------------------------------
# 1. 密码哈希配置
# ------------------------------
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """
    ✅ 标准修复：按字节截断72位（bcrypt强制限制）
    """
    # 核心：编码为字节，截断72字节，再解码（兼容所有语言/字符）
    safe_password = password.encode("utf-8")[:72].decode("utf-8", "ignore")
    return pwd_context.hash(safe_password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        # 验证时同步截断，保证一致
        safe_password = plain_password.encode("utf-8")[:72].decode("utf-8", "ignore")
        return pwd_context.verify(safe_password, hashed_password)
    except (ValueError, TypeError):
        return False

# ------------------------------
# 2. JWT 双Token逻辑（完全不动）
# ------------------------------
def create_tokens(subject: int) -> Tuple[str, str]:
    access_token_expire = datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token_payload = {"sub": str(subject), "type": "access", "exp": access_token_expire}
    access_token = jwt.encode(access_token_payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    refresh_token_expire = datetime.now(UTC) + timedelta(days=7)
    refresh_token_payload = {"sub": str(subject), "type": "refresh", "exp": refresh_token_expire}
    refresh_token = jwt.encode(refresh_token_payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return access_token, refresh_token

def create_access_token(subject: int) -> str:
    access_token_expire = datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token_payload = {"sub": str(subject), "type": "access", "exp": access_token_expire}
    return jwt.encode(access_token_payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def decode_access_token(token: str) -> Optional[int]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM], options={"verify_exp": True})
        return int(payload.get("sub")) if payload.get("type") == "access" and payload.get("sub") else None
    except JWTError:
        return None

def decode_refresh_token(token: str) -> Optional[int]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM], options={"verify_exp": True})
        return int(payload.get("sub")) if payload.get("type") == "refresh" and payload.get("sub") else None
    except JWTError:
        return None