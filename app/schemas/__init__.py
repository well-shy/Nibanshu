# 导出所有 Pydantic 模型，方便全局导入
from .user_schema import (
    UserBase,
    UserCreate,
    UserLogin,
    User,
    UserUpdate,
    UserChangePassword,
    UserDelete,
    UserArticleResponse
)
from .article_schema import (
    ArticleBase,
    ArticleCreate,
    ArticleUpdate,
    ArticleFeaturedUpdate,
    Article,
    ArticleDetail,
)
from .category_schema import CategoryBase, CategoryCreate, CategoryUpdate, Category
# from .comment_schema import CommentBase, CommentCreate, Comment
from .report_schema import ReportBase, ReportCreate, ReportUpdate, Report
from .token_schema import Token, TokenData

# 可以统一使用的命名空间（方便接口导入）
__all__ = [
    # User
    "UserBase",
    "UserCreate",
    "UserLogin",
    "User",
    "UserUpdate",
    "UserChangePassword",
    "UserDelete",
    "UserArticleResponse",
    # Article
    "ArticleBase",
    "ArticleCreate",
    "ArticleUpdate",
    "ArticleFeaturedUpdate",
    "Article",
    "ArticleDetail",
    # Category
    "CategoryBase",
    "CategoryCreate",
    "CategoryUpdate",
    "Category",
    # # Comment
    # "CommentBase",
    # "CommentCreate",
    # "Comment",
    # Report
    "ReportBase",
    "ReportCreate",
    "ReportUpdate",
    "Report",
    # Token
    "Token",
    "TokenData",
]