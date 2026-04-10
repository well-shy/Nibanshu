# app/core/database.py
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import QueuePool
import logging
import time

# 导入刚才优化的配置（必须！）
from app.core.config import settings

# ------------------------------
# 1. 从配置文件读取数据库 URL（不再硬编码）
# ------------------------------
SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

# ------------------------------
# 2. 生产级连接池配置（根据环境动态调整）
# ------------------------------
engine_args = {
    "poolclass": QueuePool,
    "pool_pre_ping": True,  # 每次使用连接前测试是否有效（防止"8小时失联"问题）
    "echo": settings.DEBUG,  # 开发环境开启 SQL 日志，生产环境自动关闭
}

if settings.ENVIRONMENT == "production":
    # 生产环境：更保守的连接池配置
    engine_args.update({
        "pool_size": 10,          # 常驻连接数（根据 CPU 核数调整，通常 5-10）
        "max_overflow": 20,       # 峰值时额外创建的连接数（总最大连接 = pool_size + max_overflow）
        "pool_recycle": 3600,     # 连接回收时间（秒，避免 MySQL "wait_timeout" 断开）
        "pool_timeout": 30,        # 获取连接超时时间（秒）
    })
else:
    # 开发环境：宽松配置
    engine_args.update({
        "pool_size": 5,
        "max_overflow": 10,
        "pool_recycle": 7200,
    })

# ------------------------------
# 3. 创建引擎（带连接池）
# ------------------------------
engine = create_engine(SQLALCHEMY_DATABASE_URL, **engine_args)

# ------------------------------
# 4. 会话工厂（保持不变）
# ------------------------------
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ------------------------------
# 5. 模型基类（SQLAlchemy 1.x & 2.x 兼容写法）
# ------------------------------
Base = declarative_base()

# ------------------------------
# 6. 依赖注入：给 API 提供数据库连接（优化版）
# ------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
        # 可选：如果是只读接口，可以在这里自动提交；写接口建议手动 commit
        # db.commit()
    except Exception as e:
        db.rollback()  # 发生错误自动回滚
        raise e
    finally:
        db.close()

# ------------------------------
# 7. 新增：启动时数据库健康检查（可选但推荐）
# ------------------------------
def check_database_connection(retries: int = 3, delay: int = 2) -> None:
    """
    应用启动时检查数据库连接，失败则重试
    :param retries: 重试次数
    :param delay: 重试间隔（秒）
    """
    logger = logging.getLogger(__name__)
    for i in range(retries):
        try:
            # 尝试执行一个简单的 SQL 测试连接
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("✅ 数据库连接成功！")
            return
        except Exception as e:
            logger.warning(f"⚠️ 数据库连接失败（第 {i+1}/{retries} 次）：{str(e)}")
            if i < retries - 1:
                time.sleep(delay)
            else:
                logger.error("❌ 数据库连接彻底失败，应用启动终止！")
                raise SystemExit(1)