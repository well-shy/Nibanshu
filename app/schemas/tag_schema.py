# app/schemas/tag_schema.py
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class TagMini(BaseModel):
    id: int
    name: str
    slug: str

    model_config = ConfigDict(from_attributes=True)


class TagPublic(BaseModel):
    id: int
    name: str
    slug: str
    sort: int

    model_config = ConfigDict(from_attributes=True)


class TagAdminCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=64)
    slug: Optional[str] = Field(None, max_length=64, description="不传则根据 name 规范化")
    sort: int = 0


class TagAdminUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=64)
    sort: Optional[int] = None
    is_disabled: Optional[bool] = None
