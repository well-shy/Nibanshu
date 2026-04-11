from pydantic import BaseModel, Field


class SiteFeaturesPublic(BaseModel):
    sponsor_page_enabled: bool = Field(description="是否展示「赞助与合作」页面及导航入口")


class SiteFeaturesUpdate(BaseModel):
    sponsor_page_enabled: bool = Field(description="是否展示「赞助与合作」页面及导航入口")
