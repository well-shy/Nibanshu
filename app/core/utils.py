# app/core/utils.py（新建文件）
import random
import string
from sqlalchemy.orm import Session
from app.models.user_model import User


def generate_random_nickname(db: Session, email: str) -> str:
    """
    自动生成友好的昵称：邮箱前缀 + 4位随机数字
    如果重复，就增加随机数字的位数
    :param db: 数据库会话
    :param email: 用户邮箱
    :return: 不重复的昵称
    """
    # 1. 提取邮箱前缀（@前面的部分）
    email_prefix = email.split("@")[0]

    # 2. 清理前缀（只保留字母、数字、下划线，去掉特殊字符）
    clean_prefix = "".join(c for c in email_prefix if c.isalnum() or c == "_")
    if not clean_prefix:
        clean_prefix = "用户"  # 如果前缀为空，用"用户"代替

    # 3. 限制前缀长度（避免太长）
    max_prefix_length = 20
    if len(clean_prefix) > max_prefix_length:
        clean_prefix = clean_prefix[:max_prefix_length]

    # 4. 生成昵称并检查是否重复
    max_attempts = 10
    for attempt in range(max_attempts):
        # 生成4位随机数字（如果重复，尝试次数越多，数字位数越多）
        num_digits = 4 + attempt
        random_suffix = "".join(random.choices(string.digits, k=num_digits))
        nickname = f"{clean_prefix}_{random_suffix}"

        # 检查数据库中是否已存在
        existing = db.query(User).filter(User.nickname == nickname).first()
        if not existing:
            return nickname

    # 5. 如果尝试了10次都重复，用UUID（兜底方案）
    import uuid
    return f"user_{uuid.uuid4().hex[:8]}"