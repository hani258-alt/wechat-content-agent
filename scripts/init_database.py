"""
数据库初始化脚本
创建数据库表和初始化数据
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.database.session_manager import db_manager
from backend.config import settings


def init_database():
    """
    初始化数据库
    创建所有表并插入初始数据
    """
    print("开始初始化数据库...")
    
    # 创建数据目录
    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    # 创建所有表
    print("创建数据库表...")
    db_manager.init_database()
    print("✓ 数据库表创建完成")
    
    # 创建示例数据（可选）
    # 如果需要，可以在这里添加初始数据
    
    print("✓ 数据库初始化完成")
    print(f"数据库路径: {settings.DATABASE_URL}")


if __name__ == "__main__":
    init_database()