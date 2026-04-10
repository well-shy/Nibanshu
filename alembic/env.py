from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

# 导入项目配置
import sys
sys.path.append(".")

# 导入项目基类 + 所有模型（当前项目的模型）
from app.core.database import Base
from app.models.user_model import User
from app.models.article_model import Article
from app.models.category_model import Category
from app.models.like_model import Like
from app.models.collect_model import Collect
from app.models.history_model import History
from app.models.report_model import Report
from app.models.admin_log_model import AdminOperationLog
from app.models.article_feedback_model import ArticleFeedback
from app.models.article_note_model import ArticleNote
from app.models.monetization_slot_model import MonetizationSlot
from app.models.site_banner_model import SiteBanner
from app.models.tag_model import Tag

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 绑定当前项目的元数据（只生成当前项目的表！）
target_metadata = Base.metadata

def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()