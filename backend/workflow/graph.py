"""
LangGraph工作流图定义
构建完整的Agent工作流状态图
"""

import json
import sys
import time

# #region agent log
def _debug_log(location: str, message: str, data: dict, hypothesis_id: str, run_id: str = "pre-fix") -> None:
    payload = json.dumps({
        "sessionId": "58c89c",
        "runId": run_id,
        "location": location,
        "message": message,
        "data": data,
        "timestamp": int(time.time() * 1000),
        "hypothesisId": hypothesis_id,
    }, ensure_ascii=False) + "\n"
    for log_path in ("debug-58c89c.log",):
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(payload)
        except Exception:
            pass
    try:
        from backend.config import settings as _settings
        data_log = _settings.DATA_DIR / "debug-58c89c.log"
        with open(data_log, "a", encoding="utf-8") as f:
            f.write(payload)
    except Exception:
        pass
# #endregion

try:
    from langgraph.graph import StateGraph, END
    # #region agent log
    import importlib.metadata as _meta
    _debug_log(
        "graph.py:import",
        "langgraph imported successfully",
        {
            "python": sys.version.split()[0],
            "pydantic": _meta.version("pydantic"),
            "langsmith": _meta.version("langsmith"),
            "langgraph": _meta.version("langgraph"),
        },
        "A",
    )
    # #endregion
except TypeError as e:
    # #region agent log
    import importlib.metadata as _meta
    _debug_log(
        "graph.py:import",
        "langgraph import TypeError",
        {
            "error": str(e),
            "python": sys.version.split()[0],
            "pydantic": _meta.version("pydantic"),
            "langsmith": _meta.version("langsmith"),
        },
        "A",
    )
    # #endregion
    raise

from backend.workflow.state import WorkflowState
from backend.workflow.nodes import (
    topic_agent_node,
    outline_agent_node,
    writer_agent_node,
    title_agent_node,
    review_agent_node,
    finalize_agent_node,
    route_decision
)
from backend.config import settings
from loguru import logger


def _route_after_node(node_name: str) -> callable:
    """
    创建节点路由函数，检查状态是否失败
    
    Args:
        node_name: 当前节点名称
        
    Returns:
        callable: 路由函数
    """
    def route(state: dict) -> str:
        # 如果状态为失败，直接结束
        if state.get("status") == "failed":
            logger.warning(f"节点 {node_name} 执行失败，终止工作流")
            return "end"
        # 否则继续到下一个节点
        return state.get("next_agent", "end")
    
    return route


def build_workflow() -> StateGraph:
    """
    构建LangGraph工作流状态图

    Returns:
        StateGraph: 编译后的工作流应用
    """
    logger.info("开始构建工作流")

    # 创建状态图
    workflow = StateGraph(WorkflowState)

    # ========================================
    # 添加节点
    # ========================================
    workflow.add_node("topic_agent", topic_agent_node)       # 选题生成
    workflow.add_node("outline_agent", outline_agent_node)   # 大纲规划
    workflow.add_node("writer_agent", writer_agent_node)     # 文章写作
    workflow.add_node("title_agent", title_agent_node)       # 标题优化
    workflow.add_node("review_agent", review_agent_node)     # 内容审核
    workflow.add_node("finalize_agent", finalize_agent_node) # 最终处理

    # ========================================
    # 添加条件边（带失败检查）
    # ========================================
    workflow.add_conditional_edges(
        "topic_agent",
        _route_after_node("topic_agent"),
        {
            "outline_agent": "outline_agent",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "outline_agent",
        _route_after_node("outline_agent"),
        {
            "writer_agent": "writer_agent",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "writer_agent",
        _route_after_node("writer_agent"),
        {
            "title_agent": "title_agent",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "title_agent",
        _route_after_node("title_agent"),
        {
            "review_agent": "review_agent",
            "end": END
        }
    )

    # ========================================
    # 添加条件边（审核后路由）
    # ========================================
    workflow.add_conditional_edges(
        "review_agent",
        route_decision,
        {
            "writer_agent": "writer_agent",   # 不通过，返回修改
            "finalize_agent": "finalize_agent", # 通过，生成最终内容
            "end": END                        # 结束
        }
    )

    # ========================================
    # 添加条件边（最终处理后结束）
    # ========================================
    workflow.add_conditional_edges(
        "finalize_agent",
        lambda state: "end",
        {
            "end": END
        }
    )

    # ========================================
    # 设置入口点
    # ========================================
    workflow.set_entry_point("topic_agent")

    logger.info("工作流构建完成")
    return workflow


def compile_workflow(with_checkpoint: bool = True) -> StateGraph:
    """
    编译工作流

    Args:
        with_checkpoint: 是否启用检查点（状态持久化）

    Returns:
        StateGraph: 编译后的工作流应用
    """
    workflow = build_workflow()

    if with_checkpoint:
        # 创建SQLite检查点存储
        checkpoint_path = str(settings.DATA_DIR / "workflow_checkpoints.db")
        # #region agent log
        import importlib.metadata as _meta
        import langgraph.checkpoint.memory as _mem_mod
        _mem_exports = [x for x in dir(_mem_mod) if not x.startswith("_")]
        _debug_log(
            "graph.py:compile_workflow",
            "checkpoint import attempt",
            {
                "langgraph_version": _meta.version("langgraph"),
                "python": sys.version.split()[0],
                "memory_exports": _mem_exports,
                "has_InMemorySaver": hasattr(_mem_mod, "InMemorySaver"),
                "has_MemorySaver": hasattr(_mem_mod, "MemorySaver"),
                "with_checkpoint": with_checkpoint,
            },
            "A",
        )
        # #endregion
        # 使用内存检查点替代 SQLite，避免线程安全问题
        # langgraph>=0.2 为 InMemorySaver，0.0.x 为 MemorySaver
        saver_class_name = "InMemorySaver"
        try:
            from langgraph.checkpoint.memory import InMemorySaver as MemoryCheckpoint
        except ImportError:
            from langgraph.checkpoint.memory import MemorySaver as MemoryCheckpoint
            saver_class_name = "MemorySaver"
        checkpoint = MemoryCheckpoint()
        # #region agent log
        _debug_log(
            "graph.py:compile_workflow",
            "memory checkpoint created",
            {"saver_class": saver_class_name},
            "A",
        )
        # #endregion
        app = workflow.compile(checkpointer=checkpoint)
        logger.info(f"工作流已编译，使用内存检查点")
    else:
        app = workflow.compile()
        logger.info("工作流已编译（无检查点）")

    return app


def execute_workflow(
    initial_state: WorkflowState,
    app: StateGraph = None,
    max_steps: int = 10
) -> WorkflowState:
    """
    执行工作流
    
    Args:
        initial_state: 初始状态
        app: 工作流应用实例
        max_steps: 最大执行步数
    
    Returns:
        WorkflowState: 最终状态
    """
    if app is None:
        app = compile_workflow()

    logger.info(f"开始执行工作流，任务ID: {initial_state['task_id']}")

    # 执行工作流
    final_state = None
    step_count = 0

    try:
        # 使用stream模式执行，获取中间状态
        config = {"configurable": {"thread_id": initial_state["task_id"]}}
        for step in app.stream(initial_state, config=config):
            step_count += 1
            node_name = list(step.keys())[0]
            state = step[node_name]
            
            logger.info(f"步骤 {step_count}: {node_name}")
            
            # 检查任务状态
            if state.get("status") in ["completed", "failed"]:
                final_state = state
                break
            
            # 检查最大步数
            if step_count >= max_steps:
                logger.warning(f"达到最大步数 ({max_steps})")
                final_state = state
                break

        if final_state is None:
            final_state = state

        logger.info(f"工作流执行完成，状态: {final_state.get('status')}")

    except Exception as e:
        logger.error(f"工作流执行失败: {str(e)}")
        # 创建失败状态
        from backend.workflow.state import mark_task_failed
        final_state = mark_task_failed(initial_state, str(e))

    return final_state


def get_workflow_graph(app: StateGraph = None) -> str:
    """
    获取工作流可视化图

    Args:
        app: 工作流应用实例

    Returns:
        str: Mermaid格式的图表字符串
    """
    if app is None:
        app = compile_workflow(with_checkpoint=False)

    try:
        # 生成Mermaid格式的图表
        from langchain_core.runnables.graph import MermaidDrawMethod
        graph = app.get_graph().draw_mermaid()
        return graph
    except Exception as e:
        logger.error(f"生成图表失败: {str(e)}")
        return ""
