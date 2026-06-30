"""
工作流节点定义
定义LangGraph状态图中的各个节点
"""

from typing import Dict, Any
from loguru import logger

from backend.agents import (
    TopicAgent,
    OutlineAgent,
    WriterAgent,
    TitleAgent,
    ReviewAgent,
    ManagerAgent
)
from backend.workflow.state import update_state_timestamp


def topic_agent_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    选题生成节点
    调用TopicAgent生成选题

    Args:
        state: 当前工作流状态

    Returns:
        Dict[str, Any]: 更新后的状态
    """
    logger.info("执行选题生成节点")
    
    try:
        agent = TopicAgent()
        state = agent.run(state)
        state["next_agent"] = "outline_agent"
        
        # 记录执行历史
        state["execution_history"].append({
            "agent": "topic_agent",
            "action": "生成选题",
            "status": "success",
            "result": f"生成了 {len(state['topics'])} 个选题"
        })
        
    except Exception as e:
        logger.error(f"选题生成失败: {str(e)}")
        state["error_message"] = str(e)
        state["status"] = "failed"
        state["execution_history"].append({
            "agent": "topic_agent",
            "action": "生成选题",
            "status": "failed",
            "error": str(e)
        })
    
    return update_state_timestamp(state)


def outline_agent_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    大纲规划节点
    调用OutlineAgent生成文章大纲

    Args:
        state: 当前工作流状态

    Returns:
        Dict[str, Any]: 更新后的状态
    """
    logger.info("执行大纲规划节点")
    
    try:
        agent = OutlineAgent()
        state = agent.run(state)
        state["next_agent"] = "writer_agent"
        
        state["execution_history"].append({
            "agent": "outline_agent",
            "action": "规划大纲",
            "status": "success",
            "result": f"生成了 {len(state['outline'].get('sections', []))} 个章节"
        })
        
    except Exception as e:
        logger.error(f"大纲规划失败: {str(e)}")
        state["error_message"] = str(e)
        state["status"] = "failed"
        state["execution_history"].append({
            "agent": "outline_agent",
            "action": "规划大纲",
            "status": "failed",
            "error": str(e)
        })
    
    return update_state_timestamp(state)


def writer_agent_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    文章写作节点
    调用WriterAgent生成文章内容

    Args:
        state: 当前工作流状态

    Returns:
        Dict[str, Any]: 更新后的状态
    """
    logger.info("执行文章写作节点")
    
    try:
        agent = WriterAgent()
        state = agent.run(state)
        state["next_agent"] = "title_agent"
        
        state["execution_history"].append({
            "agent": "writer_agent",
            "action": "撰写文章",
            "status": "success",
            "result": f"文章字数: {len(state['draft_content'])}"
        })
        
    except Exception as e:
        logger.error(f"文章写作失败: {str(e)}")
        state["error_message"] = str(e)
        state["status"] = "failed"
        state["execution_history"].append({
            "agent": "writer_agent",
            "action": "撰写文章",
            "status": "failed",
            "error": str(e)
        })
    
    return update_state_timestamp(state)


def title_agent_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    标题优化节点
    调用TitleAgent优化标题

    Args:
        state: 当前工作流状态

    Returns:
        Dict[str, Any]: 更新后的状态
    """
    logger.info("执行标题优化节点")
    
    try:
        agent = TitleAgent()
        state = agent.run(state)
        state["next_agent"] = "review_agent"
        
        state["execution_history"].append({
            "agent": "title_agent",
            "action": "优化标题",
            "status": "success",
            "result": f"优化标题: {state['optimized_title']}"
        })
        
    except Exception as e:
        logger.error(f"标题优化失败: {str(e)}")
        state["error_message"] = str(e)
        state["status"] = "failed"
        state["execution_history"].append({
            "agent": "title_agent",
            "action": "优化标题",
            "status": "failed",
            "error": str(e)
        })
    
    return update_state_timestamp(state)


def review_agent_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    内容审核节点
    调用ReviewAgent进行内容审核

    Args:
        state: 当前工作流状态

    Returns:
        Dict[str, Any]: 更新后的状态
    """
    logger.info("执行内容审核节点")
    
    try:
        agent = ReviewAgent()
        state = agent.run(state)
        
        # 根据审核结果决定下一步
        if state["review_result"] == "通过":
            state["next_agent"] = "finalize_agent"
        else:
            state["next_agent"] = "writer_agent"
            state["revision_count"] += 1
        
        state["execution_history"].append({
            "agent": "review_agent",
            "action": "内容审核",
            "status": "success",
            "result": f"审核结果: {state['review_result']}, 评分: {state['quality_score']}"
        })
        
    except Exception as e:
        logger.error(f"内容审核失败: {str(e)}")
        state["error_message"] = str(e)
        state["status"] = "failed"
        state["execution_history"].append({
            "agent": "review_agent",
            "action": "内容审核",
            "status": "failed",
            "error": str(e)
        })
    
    return update_state_timestamp(state)


def finalize_agent_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    最终处理节点
    生成摘要和封面/首图文案，完成任务

    Args:
        state: 当前工作流状态

    Returns:
        Dict[str, Any]: 更新后的状态
    """
    logger.info("执行最终处理节点")
    
    try:
        manager = ManagerAgent()
        state = manager.finalize_content(state)
        
        state["execution_history"].append({
            "agent": "finalize_agent",
            "action": "生成最终内容",
            "status": "success",
            "result": "任务完成"
        })
        
    except Exception as e:
        logger.error(f"最终处理失败: {str(e)}")
        state["error_message"] = str(e)
        state["status"] = "failed"
        state["execution_history"].append({
            "agent": "finalize_agent",
            "action": "生成最终内容",
            "status": "failed",
            "error": str(e)
        })
    
    return update_state_timestamp(state)


def route_decision(state: Dict[str, Any]) -> str:
    """
    路由决策函数
    根据当前状态决定下一步

    Args:
        state: 当前工作流状态

    Returns:
        str: 下一个节点的名称
    """
    # 检查任务状态
    if state.get("status") == "completed":
        return "end"
    
    if state.get("status") == "failed":
        return "end"
    
    # 检查重试次数
    max_revisions = 3
    if state.get("revision_count", 0) >= max_revisions:
        logger.warning(f"已达到最大重试次数 ({max_revisions})")
        return "end"
    
    # 检查审核结果
    review_result = state.get("review_result", "")
    
    if review_result == "通过":
        return "finalize_agent"
    
    if review_result == "不通过":
        return "writer_agent"
    
    # 默认继续到下一个Agent
    return state.get("next_agent", "end")