"""
工作流状态定义
使用TypedDict定义LangGraph工作流的全局状态结构
"""

from typing import TypedDict, List, Dict, Any, Optional
from datetime import datetime


class WorkflowState(TypedDict):
    """
    工作流全局状态定义
    包含所有Agent需要的输入输出数据
    """
    
    # ========================================
    # 任务信息
    # ========================================
    task_id: str                    # 任务ID
    user_goal: str                  # 用户运营目标
    target_audience: str            # 目标受众
    content_style: str              # 内容风格
    status: str                     # 任务状态 (pending/running/completed/failed)
    current_agent: str              # 当前执行的Agent
    next_agent: str                 # 下一个要执行的Agent
    revision_count: int             # 修改次数
    
    # ========================================
    # 时间戳
    # ========================================
    created_at: datetime            # 创建时间
    updated_at: datetime            # 更新时间
    completed_at: Optional[datetime]  # 完成时间
    
    # ========================================
    # Agent执行结果
    # ========================================
    topics: List[Dict[str, Any]]    # 选题列表
    selected_topic: str             # 选定选题
    outline: Dict[str, Any]         # 文章大纲
    draft_content: str              # 初稿内容
    optimized_title: str            # 优化标题
    title_options: List[Dict[str, Any]]  # 标题选项
    final_content: str              # 最终内容
    summary: str                    # 文章摘要
    cover_text: str                 # 封面文案
    
    # ========================================
    # 审核信息
    # ========================================
    review_result: str              # 审核结果 (通过/不通过)
    review_feedback: str            # 审核反馈
    review_issues: List[Dict[str, Any]]  # 问题列表
    review_summary: str             # 审核总结
    quality_score: float            # 质量评分
    
    # ========================================
    # 执行追踪
    # ========================================
    execution_history: List[Dict[str, Any]]  # 执行历史
    agent_thoughts: List[Dict[str, Any]]    # Agent思考链
    
    # ========================================
    # 错误信息
    # ========================================
    error_message: Optional[str]    # 错误信息


def create_initial_state(user_goal: str, **kwargs) -> WorkflowState:
    """
    创建初始工作流状态

    Args:
        user_goal: 用户运营目标
        **kwargs: 额外参数

    Returns:
        WorkflowState: 初始状态
    """
    from backend.core import generate_id, get_current_time
    from backend.config import settings

    now = get_current_time()
    state: WorkflowState = {
        "task_id": generate_id("task"),
        "user_goal": user_goal,
        "target_audience": kwargs.get("target_audience", settings.DEFAULT_TARGET_AUDIENCE),
        "content_style": kwargs.get("content_style", settings.DEFAULT_CONTENT_STYLE),
        "status": "running",
        "current_agent": "",
        "next_agent": "topic_agent",
        "revision_count": 0,
        "created_at": now,
        "updated_at": now,
        "completed_at": None,
        "topics": [],
        "selected_topic": "",
        "outline": {},
        "draft_content": "",
        "optimized_title": "",
        "title_options": [],
        "final_content": "",
        "summary": "",
        "cover_text": "",
        "review_result": "",
        "review_feedback": "",
        "review_issues": [],
        "review_summary": "",
        "quality_score": 0.0,
        "execution_history": [],
        "agent_thoughts": [],
        "error_message": None
    }
    
    # 合并额外参数
    state.update(kwargs)
    return state


def update_state_timestamp(state: WorkflowState) -> WorkflowState:
    """
    更新状态的时间戳

    Args:
        state: 当前状态

    Returns:
        WorkflowState: 更新后的状态
    """
    from backend.core import get_current_time
    state["updated_at"] = get_current_time()
    return state


def mark_task_completed(state: WorkflowState) -> WorkflowState:
    """
    标记任务完成

    Args:
        state: 当前状态

    Returns:
        WorkflowState: 更新后的状态
    """
    from backend.core import get_current_time
    state["status"] = "completed"
    state["completed_at"] = get_current_time()
    state["updated_at"] = get_current_time()
    return state


def mark_task_failed(state: WorkflowState, error_message: str) -> WorkflowState:
    """
    标记任务失败

    Args:
        state: 当前状态
        error_message: 错误信息

    Returns:
        WorkflowState: 更新后的状态
    """
    from backend.core import get_current_time
    state["status"] = "failed"
    state["error_message"] = error_message
    state["completed_at"] = get_current_time()
    state["updated_at"] = get_current_time()
    return state