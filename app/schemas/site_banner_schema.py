from pydantic import BaseModel, Field, field_validator
from typing import Optional


ALLOWED_BANNER_KEYS = {"home_main_banner"}


class SiteBannerUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=120)
    subtitle: Optional[str] = Field(None, max_length=255)
    image_url: Optional[str] = Field(None, max_length=500)
    link_url: Optional[str] = Field(None, max_length=500)
    enabled: Optional[bool] = None
    sort: Optional[int] = Field(None, ge=0, le=9999)

    @field_validator("image_url", "link_url")
    @classmethod
    def validate_url_like(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        text = value.strip()
        if not text:
            return ""
        if text.startswith("/") or text.startswith("http://") or text.startswith("https://"):
            return text
        raise ValueError("链接仅支持 / 开头或 http(s) URL")
