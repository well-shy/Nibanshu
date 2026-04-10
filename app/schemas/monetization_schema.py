import re
from typing import Optional
from urllib.parse import urlparse

from pydantic import BaseModel, field_validator


MONETIZATION_URL_MAX_LEN = 1024

ALLOWED_SLOT_KEYS = {
    "home_top_banner",
    "home_feed_inline_1",
    "article_inline_mid",
    "author_top_banner",
}


def _validate_monetization_url(raw: Optional[str]) -> Optional[str]:
    if raw is None:
        return None
    if not isinstance(raw, str):
        raise ValueError("链接格式无效")
    s = raw.strip()
    if not s:
        return None
    if len(s) > MONETIZATION_URL_MAX_LEN:
        raise ValueError(f"链接长度不能超过 {MONETIZATION_URL_MAX_LEN}")
    if s.startswith("/"):
        if ".." in s or "\n" in s or "\r" in s:
            raise ValueError("相对路径不合法")
        if not s.startswith("/static/"):
            raise ValueError("相对路径仅允许以 /static/ 开头")
        if not re.match(r"^/static/[\w\-./?#=&%~+]+$", s, re.I):
            raise ValueError("路径格式无效")
        return s
    parsed = urlparse(s)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("仅支持 http(s) 或本站 /static/ 路径")
    if not parsed.netloc:
        raise ValueError("链接无效")
    if parsed.scheme == "http":
        host = (parsed.hostname or "").lower()
        if host not in ("localhost", "127.0.0.1"):
            raise ValueError("外网链接请使用 https")
    return s


class MonetizationSlotUpdate(BaseModel):
    enabled: Optional[bool] = None
    label: Optional[str] = None
    placeholder_text: Optional[str] = None
    image_url: Optional[str] = None
    link_url: Optional[str] = None
    sort: Optional[int] = None

    @field_validator("label")
    def validate_label(cls, v):
        if v is None:
            return v
        value = v.strip()
        if not value:
            raise ValueError("label 不能为空")
        if len(value) > 20:
            raise ValueError("label 最多 20 个字符")
        return value

    @field_validator("placeholder_text")
    def validate_placeholder_text(cls, v):
        if v is None:
            return v
        value = v.strip()
        if len(value) > 500:
            raise ValueError("placeholder_text 最多 500 个字符")
        return value

    @field_validator("image_url", "link_url", mode="before")
    @classmethod
    def validate_image_and_link_urls(cls, v):
        return _validate_monetization_url(v)
