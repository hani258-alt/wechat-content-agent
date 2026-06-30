"""
环境检查和配置脚本
检查依赖和环境配置是否正确
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.bootstrap import add_local_site_packages
from backend.console import configure_console

add_local_site_packages()
configure_console()


def check_python_version():
    """检查Python版本"""
    print("🐍 检查Python版本...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print(f"❌ Python版本过低: {version.major}.{version.minor}")
        print("   请使用Python 3.9或更高版本")
        return False
    print(f"✅ Python版本: {version.major}.{version.minor}.{version.micro}")
    return True


def check_dependencies():
    """检查依赖是否已安装"""
    print("\n📦 检查依赖包...")
    
    required_packages = [
        "streamlit",
        "langchain",
        "langgraph",
        "openai",
        "sqlalchemy",
        "pydantic",
        "pydantic_settings",
        "loguru",
        "jinja2"
    ]
    
    all_ok = True
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - 未安装")
            all_ok = False
    
    return all_ok


def check_environment():
    """检查环境变量配置"""
    print("\n🔧 检查环境变量...")
    
    from backend.config import settings
    
    checks = [
        ("APP_NAME", settings.APP_NAME),
        ("APP_VERSION", settings.APP_VERSION),
        ("DATABASE_URL", settings.DATABASE_URL),
    ]
    
    for name, value in checks:
        print(f"✅ {name}: {value}")
    
    # 检查API配置
    if not settings.OPENAI_API_KEY:
        print("⚠️ 警告: OPENAI_API_KEY 未设置")
        print("   请在 .env 文件或环境变量中设置 API密钥")
        return False
    
    print("✅ API密钥已配置")
    return True


def check_database():
    """检查数据库连接"""
    print("\n💾 检查数据库...")
    
    try:
        from sqlalchemy import text
        from backend.database.session_manager import db_manager, get_session
        
        # 创建表
        db_manager.init_database()
        print("✅ 数据库表已创建")
        
        # 测试连接
        with get_session() as session:
            result = session.execute(text("SELECT 1")).fetchone()
            if result:
                print("✅ 数据库连接正常")
                return True
        
    except Exception as e:
        print(f"❌ 数据库错误: {str(e)}")
        return False
    
    return False


def check_directories():
    """检查必要目录"""
    print("\n📁 检查目录结构...")
    
    from backend.config import settings
    
    required_dirs = [
        settings.DATA_DIR,
        settings.LOG_DIR,
        settings.PROMPT_DIR,
    ]
    
    for dir_path in required_dirs:
        if dir_path.exists():
            print(f"✅ {dir_path}")
        else:
            print(f"⚠️ {dir_path} - 目录不存在，正在创建...")
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"✅ {dir_path} - 已创建")
    
    return True


def check_prompts():
    """检查Prompt模板"""
    print("\n📝 检查Prompt模板...")
    
    try:
        from backend.prompts import register_templates, prompt_manager
        
        register_templates()
        
        templates = prompt_manager.list_templates()
        print(f"✅ 已注册 {len(templates)} 个Prompt模板:")
        
        for template in templates[:5]:
            print(f"   - {template}")
        
        if len(templates) > 5:
            print(f"   ... 还有 {len(templates) - 5} 个")
        
        return True
    
    except Exception as e:
        print(f"❌ Prompt加载失败: {str(e)}")
        return False


def run_all_checks():
    """运行所有检查"""
    print("=" * 60)
    print("🔍 AI珠宝电商内容Agent - 环境检查")
    print("=" * 60)
    
    results = []
    
    results.append(("Python版本", check_python_version()))
    results.append(("依赖包", check_dependencies()))
    results.append(("目录结构", check_directories()))
    results.append(("Prompt模板", check_prompts()))
    results.append(("环境变量", check_environment()))
    results.append(("数据库", check_database()))
    
    print("\n" + "=" * 60)
    print("📊 检查结果汇总")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 所有检查通过！项目已准备就绪")
        print("\n启动方式:")
        print("  streamlit run frontend/app.py")
    else:
        print("\n⚠️ 部分检查未通过，请修复后再试")
        print("\n常见问题解决:")
        print("  1. 安装依赖: pip install -r requirements.txt")
        print("  2. 配置环境变量: 复制 .env.example 为 .env 并填写配置")
        print("  3. 初始化数据库: python scripts/init_database.py")
    
    return all_passed


if __name__ == "__main__":
    success = run_all_checks()
    sys.exit(0 if success else 1)
