"""
数据库初始化脚本
创建所有必要的数据表
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.bootstrap import add_local_site_packages
from backend.console import configure_console

add_local_site_packages()
configure_console()

from backend.config import settings, ensure_directories
from backend.database.session_manager import db_manager


def init_database():
    """
    初始化数据库
    创建所有必要的数据表
    """
    print("=" * 60)
    print("AI珠宝电商内容Agent - 数据库初始化")
    print("=" * 60)

    # 确保目录存在
    ensure_directories()
    print(f"✓ 数据目录已创建: {settings.DATA_DIR}")
    print(f"✓ 日志目录已创建: {settings.LOG_DIR}")

    # 创建数据表
    db_manager.init_database()
    print(f"✓ 数据库已创建: {settings.DATABASE_PATH}")
    print("✓ 数据表已初始化")

    print("\n" + "=" * 60)
    print("数据库初始化完成！")
    print("=" * 60)


if __name__ == "__main__":
    init_database()
