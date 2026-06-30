"""
测试修复是否生效
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from backend.bootstrap import add_local_site_packages
from backend.console import configure_console

add_local_site_packages()
configure_console()

from backend.workflow.graph import compile_workflow, execute_workflow
from backend.workflow.state import create_initial_state

def test_workflow():
    """测试工作流执行"""
    print("🚀 测试工作流执行...")
    
    # 创建测试初始状态
    initial_state = create_initial_state(
        user_goal="测试运营目标",
        target_audience="测试受众",
        content_style="轻松活泼"
    )
    
    print(f"📋 任务ID: {initial_state['task_id']}")
    
    # 执行工作流（不使用checkpoint，快速测试）
    try:
        final_state = execute_workflow(initial_state, max_steps=3)
        print(f"✅ 工作流执行完成! 状态: {final_state['status']}")
        return True
    except Exception as e:
        print(f"❌ 工作流执行失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_workflow()
