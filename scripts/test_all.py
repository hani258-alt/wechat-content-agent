"""
测试脚本
测试各个模块的功能
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

import time


def test_imports():
    """测试模块导入"""
    print("\n1️⃣ 测试模块导入...")
    
    try:
        from backend.config import settings
        print("✅ backend.config")
        
        from backend.prompts import register_templates
        print("✅ backend.prompts")
        
        from backend.database import get_session
        print("✅ backend.database")
        
        from backend.agents import BaseAgent, TopicAgent
        print("✅ backend.agents")
        
        from backend.workflow import create_initial_state
        print("✅ backend.workflow")
        
        from backend.services import ArticleService
        print("✅ backend.services")
        
        print("\n✅ 所有模块导入成功")
        return True
    
    except Exception as e:
        print(f"\n❌ 模块导入失败: {str(e)}")
        return False


def test_database():
    """测试数据库"""
    print("\n2️⃣ 测试数据库...")
    
    try:
        from backend.database.models import create_tables
        from backend.database.session_manager import get_session
        
        # 创建表
        create_tables()
        print("✅ 数据库表创建成功")
        
        # 测试连接
        with get_session() as session:
            result = session.execute("SELECT 1").fetchone()
            if result:
                print("✅ 数据库连接正常")
        
        return True
    
    except Exception as e:
        print(f"\n❌ 数据库测试失败: {str(e)}")
        return False


def test_prompts():
    """测试Prompt模板"""
    print("\n3️⃣ 测试Prompt模板...")
    
    try:
        from backend.prompts import register_templates, prompt_manager
        
        # 注册模板
        register_templates()
        print("✅ Prompt模板注册成功")
        
        # 获取模板列表
        templates = prompt_manager.list_templates()
        print(f"✅ 已加载 {len(templates)} 个模板")
        
        # 测试模板渲染
        template = prompt_manager.get_template("topic_generation_basic")
        if template:
            rendered = template.render(
                user_goal="测试目标",
                target_audience="测试受众",
                content_style="轻松活泼"
            )
            print(f"✅ 模板渲染成功，长度: {len(rendered)} 字符")
        
        return True
    
    except Exception as e:
        print(f"\n❌ Prompt测试失败: {str(e)}")
        return False


def test_agents():
    """测试Agent"""
    print("\n4️⃣ 测试Agent...")
    
    try:
        from backend.agents import TopicAgent, OutlineAgent
        
        # 测试TopicAgent
        topic_agent = TopicAgent()
        print("✅ TopicAgent初始化成功")
        
        # 测试OutlineAgent
        outline_agent = OutlineAgent()
        print("✅ OutlineAgent初始化成功")
        
        return True
    
    except Exception as e:
        print(f"\n❌ Agent测试失败: {str(e)}")
        return False


def test_workflow():
    """测试工作流"""
    print("\n5️⃣ 测试工作流...")
    
    try:
        from backend.workflow import (
            create_initial_state,
            build_workflow,
            compile_workflow
        )
        
        # 测试创建初始状态
        state = create_initial_state(
            user_goal="测试目标",
            target_audience="测试受众",
            content_style="轻松活泼"
        )
        print("✅ 工作流状态创建成功")
        print(f"   任务ID: {state['task_id']}")
        
        # 测试构建工作流
        workflow = build_workflow()
        print("✅ 工作流构建成功")
        
        # 测试编译工作流
        app = compile_workflow(with_checkpoint=False)
        print("✅ 工作流编译成功")
        
        return True
    
    except Exception as e:
        print(f"\n❌ 工作流测试失败: {str(e)}")
        return False


def test_services():
    """测试服务"""
    print("\n6️⃣ 测试服务...")
    
    try:
        from backend.services import ArticleService
        
        service = ArticleService()
        print("✅ ArticleService初始化成功")
        
        # 测试统计功能
        stats = service.get_statistics()
        print(f"✅ 统计功能正常，总文章数: {stats['total']}")
        
        return True
    
    except Exception as e:
        print(f"\n❌ 服务测试失败: {str(e)}")
        return False


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("🧪 AI珠宝电商内容Agent - 测试套件")
    print("=" * 60)
    
    tests = [
        ("模块导入", test_imports),
        ("数据库", test_database),
        ("Prompt模板", test_prompts),
        ("Agent", test_agents),
        ("工作流", test_workflow),
        ("服务", test_services)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n❌ {test_name}测试异常: {str(e)}")
            results.append((test_name, False))
    
    # 打印结果汇总
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print("=" * 60)
    print(f"总计: {passed}/{len(results)} 项测试通过")
    
    if passed == len(results):
        print("\n🎉 所有测试通过！项目已准备就绪")
        print("\n启动应用:")
        print("  streamlit run frontend/app.py")
    else:
        print(f"\n⚠️ {len(results) - passed} 项测试失败，请检查")
    
    return passed == len(results)


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
