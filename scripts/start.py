"""
一键启动脚本
启动AI珠宝电商内容Agent系统
"""

import subprocess
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.bootstrap import add_local_site_packages
from backend.console import configure_console

add_local_site_packages()
configure_console()


def print_banner():
    """打印横幅"""
    print("=" * 60)
    print("💎 AI珠宝电商内容Agent")
    print("=" * 60)
    print()


def check_environment():
    """检查环境"""
    print("🔍 检查环境...")
    
    # 检查Python版本
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("❌ Python版本过低，需要Python 3.9+")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    
    # 检查依赖
    try:
        import streamlit
        import langchain
        import langgraph
        import sqlalchemy
        import loguru
        print("✅ 所有依赖已安装")
    except ImportError as e:
        print(f"❌ 缺少依赖: {str(e)}")
        print("请运行: pip install -r requirements.txt")
        return False
    
    return True


def check_configuration():
    """检查配置"""
    print("\n⚙️ 检查配置...")
    
    # 设置正确的PYTHONPATH
    project_root = str(Path(__file__).parent.parent)
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    
    # 检查.env文件
    if not Path(".env").exists():
        print("⚠️ .env 文件不存在，正在创建...")
        if Path(".env.example").exists():
            with open(".env.example", "r", encoding="utf-8") as f:
                content = f.read()
            with open(".env", "w", encoding="utf-8") as f:
                f.write(content)
            print("✅ .env 文件已创建")
            print("⚠️ 请编辑 .env 文件，填入你的API密钥")
        else:
            print("❌ .env.example 文件不存在")
            return False
    else:
        print("✅ .env 文件存在")
    
    # 检查API密钥
    try:
        from backend.config import settings
        if not settings.OPENAI_API_KEY:
            print("⚠️ 警告: OPENAI_API_KEY 未设置")
            print("请在 .env 文件中设置 API密钥")
            return False
        print("✅ API密钥已配置")
    except Exception as e:
        print(f"❌ 配置错误: {str(e)}")
        return False
    
    return True


def initialize_database():
    """初始化数据库"""
    print("\n💾 初始化数据库...")
    
    try:
        # 创建数据目录
        Path("data").mkdir(exist_ok=True)
        
        # 设置正确的PYTHONPATH
        project_root = str(Path(__file__).parent.parent)
        if project_root not in sys.path:
            sys.path.insert(0, project_root)
        
        from backend.database.session_manager import db_manager
        
        db_manager.init_database()
        print("✅ 数据库表已创建")
        
    except Exception as e:
        print(f"❌ 数据库初始化失败: {str(e)}")
        return False
    
    return True


def start_application():
    """启动应用"""
    print("\n🚀 启动应用...")
    print("=" * 60)
    print("应用将在浏览器中打开，地址: http://localhost:8501")
    print("按 Ctrl+C 停止应用")
    print("=" * 60)
    
    try:
        # 使用subprocess启动streamlit
        subprocess.run(["streamlit", "run", "frontend/app.py"], check=True)
    except KeyboardInterrupt:
        print("\n\n👋 应用已停止")
    except Exception as e:
        print(f"\n❌ 启动失败: {str(e)}")
        return False
    
    return True


def main():
    """主函数"""
    print_banner()
    
    # 环境检查
    if not check_environment():
        print("\n❌ 环境检查失败，请修复后再试")
        sys.exit(1)
    
    # 配置检查
    if not check_configuration():
        print("\n⚠️ 配置检查有警告，但继续启动...")
    
    # 数据库初始化
    if not initialize_database():
        print("\n❌ 数据库初始化失败")
        sys.exit(1)
    
    # 启动应用
    start_application()


if __name__ == "__main__":
    main()
