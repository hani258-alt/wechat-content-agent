"""
开发环境启动脚本
用于快速启动后端服务和前端界面
"""

import sys
import subprocess
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.bootstrap import add_local_site_packages
from backend.console import configure_console

add_local_site_packages()
configure_console()


def install_dependencies():
    """安装项目依赖"""
    print("=" * 60)
    print("安装项目依赖...")
    print("=" * 60)
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])


def init_database():
    """初始化数据库"""
    print("\n" + "=" * 60)
    print("初始化数据库...")
    print("=" * 60)
    subprocess.run([sys.executable, "scripts/init_db.py"])


def run_backend():
    """启动后端服务"""
    print("\n" + "=" * 60)
    print("启动后端服务...")
    print("=" * 60)
    subprocess.run([sys.executable, "backend/main.py"])


def run_frontend():
    """启动前端界面"""
    print("\n" + "=" * 60)
    print("启动前端界面...")
    print("=" * 60)
    subprocess.run([sys.executable, "-m", "streamlit", "run", "frontend/app.py"])


def main():
    """主函数"""
    print("=" * 60)
    print("AI珠宝电商内容Agent - 开发环境启动")
    print("=" * 60)
    print("\n请选择操作：")
    print("1. 安装依赖")
    print("2. 初始化数据库")
    print("3. 启动后端服务")
    print("4. 启动前端界面")
    print("5. 全部启动（依赖 -> 数据库 -> 后端）")
    print("0. 退出")

    while True:
        choice = input("\n请输入选项 (0-5): ").strip()

        if choice == "1":
            install_dependencies()
        elif choice == "2":
            init_database()
        elif choice == "3":
            run_backend()
        elif choice == "4":
            run_frontend()
        elif choice == "5":
            install_dependencies()
            init_database()
            run_backend()
        elif choice == "0":
            print("\n再见！")
            break
        else:
            print("无效选项，请重新输入")


if __name__ == "__main__":
    main()
