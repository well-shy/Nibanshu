# app/core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import Literal


class Settings(BaseSettings):
    # ------------------------------
    # 基础配置
    # ------------------------------
    PROJECT_NAME: str = "泥板书网站"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: Literal["development", "testing", "production"] = "development"

    # ------------------------------
    # 数据库配置（开发环境给默认值）
    # ------------------------------
    DATABASE_URL: str = "mysql+pymysql://Nibanshu:ZbdaPNKKd8wE4Sme@127.0.0.1:3306/nibanshu?charset=utf8mb4"

    # ------------------------------
    # JWT 配置（开发环境给默认值）
    # ------------------------------
    SECRET_KEY: str = "1wkaS0GQj_2s_tHyEsHOAwAqYXuWsXjAxc-DlgSIBBlTtLySSgDxcm-dMwPMTEjE-UaUbpR5TMWjZQI4XNjAJw"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7天

    # ------------------------------
    # CORS 配置（用字符串，在 @property 中解析）
    # ------------------------------
    # 注意：这里改成字符串类型，.env 文件中用逗号分隔
    BACKEND_CORS_ORIGINS_STR: str = "http://localhost,http://localhost:3000,http://localhost:8080"

    # 动态解析成 List[str]
    @property
    def BACKEND_CORS_ORIGINS(self) -> list[str]:
        if not self.BACKEND_CORS_ORIGINS_STR:
            return []
        return [origin.strip() for origin in self.BACKEND_CORS_ORIGINS_STR.split(",")]

    # ------------------------------
    # 上传文件配置
    # ------------------------------
    MAX_UPLOAD_SIZE_MB: int = 10

    # ------------------------------
    # M1 首页：精选 + 新内容（与 PHASE1_ACCEPTANCE_CHECKLIST §A 对齐）
    # ------------------------------
    FEATURED_RECENT_DAYS: int = 14  # 无人工精选时，候选池取「近 N 天」公开文章
    FEATURED_MAX_DAYS: int = 21  # 人工精选展示窗口（超过则不再出现在精选区，需重新标记）
    M1_NEW_WINDOW_DAYS: int = 7  # 「新内容」流：近 N 天发布优先排序

    # M3 单层标签（每篇文章最多绑定数）
    M3_MAX_TAGS_PER_ARTICLE: int = 8

    # ------------------------------
    # 调试模式（根据环境自动调整）
    # ------------------------------
    @property
    def DEBUG(self) -> bool:
        return self.ENVIRONMENT == "development"

    # ------------------------------
    # Pydantic v2 配置（去掉 env_parse_methods）
    # ------------------------------
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True
    )


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()