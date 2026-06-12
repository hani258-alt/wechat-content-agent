"""
工作流模块
使用LangGraph实现Agent工作流编排

导出:
    - WorkflowState: 工作流状态定义
    - build_workflow: 构建工作流
    - compile_workflow: 编译工作流
    - execute_workflow: 执行工作流
    - get_workflow_graph: 获取工作流可视化图
    - create_initial_state: 创建初始状态
    - get_execution_timeline: 获取执行时间线
    - get_node_status: 获取节点状态
    - get_agent_thought_chain: 获取Agent思考链
"""

# 在模块加载时自动注册Prompt模板
from backend.prompts import register_templates
register_templates()

# 导出状态定义
from backend.workflow.state import (
    WorkflowState,
    create_initial_state,
    update_state_timestamp,
    mark_task_completed,
    mark_task_failed
)

# 导出节点定义
from backend.workflow.nodes import (
    topic_agent_node,
    outline_agent_node,
    writer_agent_node,
    title_agent_node,
    review_agent_node,
    finalize_agent_node,
    route_decision
)

# 导出工作流构建函数
from backend.workflow.graph import (
    build_workflow,
    compile_workflow,
    execute_workflow,
    get_workflow_graph
)

# 导出可视化组件
from backend.workflow.visualizer import (
    WorkflowVisualizer,
    visualizer,
    get_workflow_graph as get_graph_mermaid,
    get_execution_timeline,
    get_node_status,
    get_agent_thought_chain,
    get_state_summary
)

__all__ = [
    # 状态定义
    "WorkflowState",
    "create_initial_state",
    "update_state_timestamp",
    "mark_task_completed",
    "mark_task_failed",
    
    # 节点定义
    "topic_agent_node",
    "outline_agent_node",
    "writer_agent_node",
    "title_agent_node",
    "review_agent_node",
    "finalize_agent_node",
    "route_decision",
    
    # 工作流构建
    "build_workflow",
    "compile_workflow",
    "execute_workflow",
    "get_workflow_graph",
    
    # 可视化组件
    "WorkflowVisualizer",
    "visualizer",
    "get_graph_mermaid",
    "get_execution_timeline",
    "get_node_status",
    "get_agent_thought_chain",
    "get_state_summary"
]