import bcrypt
from jose import JWTError, jwt
from datetime import datetime, timedelta, UTC
from typing import Optional, Tuple
from app.core.config import settings


def _password_bytes(password: str) -> bytes:
    """bcrypt 仅处理前 72 字节（UTF-8）。"""
    return password.encode("utf-8")[:72]


def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(_password_bytes(password), bcrypt.gensalt()).decode("ascii")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        if not hashed_password:
            return False
        hp = (
            hashed_password.encode("utf-8")
            if isinstance(hashed_password, str)
            else hashed_password
        )
        return bcrypt.checkpw(_password_bytes(plain_password), hp)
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