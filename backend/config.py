"""
配置文件
管理项目的所有配置项，包括API密钥、数据库路径、Agent参数等
"""

import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class Settings(BaseSettings):
    """
    项目配置类
    使用pydantic进行配置管理和验证
    """

    # ========================================
    # OpenAI API配置
    # ========================================
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_API_BASE: str = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
    OPENAI_MODEL_NAME: str = os.getenv("OPENAI_MODEL_NAME", "gpt-4")

    # ========================================
    # 数据库配置
    # ========================================
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./data/database.db"
    )

    # ========================================
    # 日志配置
    # ========================================
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "./data/logs/app.log")

    # ========================================
    # 应用配置
    # ========================================
    APP_NAME: str = os.getenv("APP_NAME", "AI珠宝电商内容Agent")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"

    # ========================================
    # 服务器配置
    # ========================================
    BACKEND_HOST: str = os.getenv("BACKEND_HOST", "0.0.0.0")
    BACKEND_PORT: int = int(os.getenv("BACKEND_PORT", "8000"))

    # ========================================
    # Agent配置
    # ========================================
    MAX_REVISION_COUNT: int = int(os.getenv("MAX_REVISION_COUNT", "3"))
    DEFAULT_CONTENT_STYLE: str = os.getenv("DEFAULT_CONTENT_STYLE", "轻松活泼")
    DEFAULT_TARGET_AUDIENCE: str = os.getenv("DEFAULT_TARGET_AUDIENCE", "25-40岁轻奢珠宝消费者")

    # ========================================
    # 项目路径配置
    # ========================================
    # 项目根目录
    BASE_DIR: Path = Path(__file__).resolve().parent.parent

    # 数据目录
    DATA_DIR: Path = BASE_DIR / "data"

    # 日志目录
    LOG_DIR: Path = DATA_DIR / "logs"

    # 数据库路径
    DATABASE_PATH: Path = DATA_DIR / "database.db"

    # Prompt模板目录
    PROMPT_DIR: Path = BASE_DIR / "backend" / "prompts"

    class Config:
        """Pydantic配置"""
        env_file = ".env"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()


def ensure_directories():
    """
    确保必要的目录存在
    如果目录不存在，则创建
    """
    # 确保数据目录存在
    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 确保日志目录存在
    settings.LOG_DIR.mkdir(parents=True, exist_ok=True)


def get_database_url() -> str:
    """
    获取数据库URL
    确保数据库目录存在

    Returns:
        str: 数据库连接URL
    """
    ensure_directories()
    return f"sqlite:///{settings.DATABASE_PATH}"


# 项目启动时确保目录存在
ensure_directories()