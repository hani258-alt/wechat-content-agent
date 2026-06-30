"""
流程调度Agent
负责整个工作流的调度和状态管理
"""

from typing import Dict, Any, Optional, Callable
from loguru import logger

from backend.agents.base_agent import BaseAgent
from backend.config import settings


class ManagerAgent(BaseAgent):
    """
    流程调度Agent
    负责管理整个文章生成流程的执行顺序和状态流转
    """

    def __init__(self):
        """初始化流程调度Agent"""
        super().__init__("ManagerAgent")
        self.max_revisions = settings.MAX_REVISION_COUNT

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行流程调度

        Args:
            state: 当前工作流状态

        Returns:
            Dict[str, Any]: 更新后的状态，包含下一步执行的Agent名称
        """
        logger.info(f"{self.agent_name} 开始执行")

        # 检查任务状态
        if not state.get("task_id"):
            # 新任务，初始化状态
            state = self._initialize_state(state)

        # 确定下一步执行的Agent
        next_agent = self._determine_next_agent(state)

        # 更新状态
        state["next_agent"] = next_agent
        state["current_agent"] = self.agent_name

        logger.info(f"{self.agent_name} 执行完成，下一步: {next_agent}")
        return state

    def _initialize_state(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        初始化任务状态

        Args:
            state: 输入状态

        Returns:
            Dict[str, Any]: 初始化后的状态
        """
        from backend.core import generate_id, get_current_time

        new_state = {
            "task_id": state.get("task_id", generate_id("task")),
            "user_goal": state.get("user_goal", ""),
            "target_audience": state.get("target_audience", settings.DEFAULT_TARGET_AUDIENCE),
            "content_style": state.get("content_style", settings.DEFAULT_CONTENT_STYLE),
            "status": "running",
            "current_agent": self.agent_name,
            "next_agent": "topic_agent",
            "revision_count": 0,
            "created_at": get_current_time(),
            "updated_at": get_current_time(),
            
            # Agent执行结果
            "topics": [],
            "selected_topic": "",
            "outline": {},
            "draft_content": "",
            "optimized_title": "",
            "title_options": [],
            "final_content": "",
            "summary": "",
            "cover_text": "",
            
            # 审核信息
            "review_result": "",
            "review_feedback": "",
            "review_issues": [],
            "review_summary": "",
            "quality_score": 0,
            
            # 执行追踪
            "execution_history": [],
            "agent_thoughts": []
        }

        # 合并用户输入的额外参数
        new_state.update(state)
        return new_state

    def _determine_next_agent(self, state: Dict[str, Any]) -> str:
        """
        根据当前状态决定下一个执行的Agent

        Args:
            state: 当前状态

        Returns:
            str: 下一个Agent的名称
        """
        # 检查是否需要结束
        if state.get("status") == "completed":
            return "end"

        # 检查是否需要重试
        revision_count = state.get("revision_count", 0)
        if revision_count >= self.max_revisions:
            logger.warning(f"已达到最大重试次数 ({self.max_revisions})")
            return "end"

        # 根据状态决定下一步
        if not state.get("topics") or len(state["topics"]) == 0:
            return "topic_agent"
        
        if not state.get("selected_topic"):
            # 如果没有选择选题，默认选择第一个
            if state.get("topics"):
                state["selected_topic"] = state["topics"][0].get("title", "")
            return "outline_agent"
        
        if not state.get("outline") or state["outline"] == {}:
            return "outline_agent"
        
        if not state.get("draft_content"):
            return "writer_agent"
        
        if not state.get("optimized_title"):
            return "title_agent"
        
        if not state.get("review_result"):
            return "review_agent"
        
        # 审核结果处理
        if state["review_result"] == "不通过":
            # 需要修改，返回WriterAgent
            state["revision_count"] = revision_count + 1
            return "writer_agent"
        
        if state["review_result"] == "通过":
            # 审核通过，生成最终内容
            return "finalize_agent"
        
        return "end"

    def finalize_content(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成最终内容（摘要和封面文案）

        Args:
            state: 当前状态

        Returns:
            Dict[str, Any]: 更新后的状态
            
        Raises:
            ValueError: 当关键输入缺失或LLM调用失败时
        """
        logger.info(f"{self.agent_name} 开始生成最终内容")

        title = state.get("optimized_title", "")
        content = state.get("draft_content", "")

        if not title or not content:
            error_msg = "缺少标题或文章内容"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # 生成摘要
        content_channel = state.get("content_channel", "微信公众号")
        try:
            summary = self._generate_summary(title, content, content_channel)
        except Exception as e:
            error_msg = f"摘要生成失败: {str(e)}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        state["summary"] = summary

        # 生成封面/首图文案
        try:
            cover_text = self._generate_cover_text(title, summary, content_channel)
        except Exception as e:
            error_msg = f"封面文案生成失败: {str(e)}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        state["cover_text"] = cover_text

        # 设置最终内容
        state["final_content"] = content
        state["status"] = "completed"

        logger.info(f"{self.agent_name} 最终内容生成完成")
        return state

    def _generate_summary(self, title: str, content: str, content_channel: str = "微信公众号") -> str:
        """
        生成文章摘要

        Args:
            title: 文章标题
            content: 文章内容
            content_channel: 发布渠道

        Returns:
            str: 摘要内容
        """
        prompt = f"""
请为以下珠宝电商内容生成一个简短的摘要（不超过100字），适配{content_channel}渠道：

标题: {title}

内容: {content[:500]}...

输出格式：直接输出摘要内容
"""

        try:
            return self.call_llm(prompt, format_json=False).strip()
        except Exception as e:
            logger.error(f"摘要生成失败: {str(e)}")
            return ""

    def _generate_cover_text(self, title: str, summary: str, content_channel: str = "微信公众号") -> str:
        """
        生成封面/首图文案

        Args:
            title: 文章标题
            summary: 文章摘要
            content_channel: 发布渠道

        Returns:
            str: 封面/首图文案
        """
        channel_requirements = {
            "微信公众号": "适合公众号封面的文案，简洁有力，不超过20字",
            "小红书": "适合小红书首图或封面的吸睛文案，可带情绪共鸣，不超过25字",
            "电商详情页": "适合电商主图或详情页首屏的卖点文案，突出品类与核心卖点，不超过30字",
            "朋友圈/社群": "适合朋友圈或社群传播的短文案，亲切有感染力，不超过20字",
        }
        requirement = channel_requirements.get(content_channel, channel_requirements["微信公众号"])

        prompt = f"""
请为以下珠宝电商内容生成{requirement}：

标题: {title}
摘要: {summary}
发布渠道: {content_channel}

要求：
1. 简洁有力，吸引眼球
2. 符合{content_channel}的传播风格
3. 避免广告法绝对化用语

输出格式：直接输出文案内容
"""

        try:
            return self.call_llm(prompt, format_json=False).strip()
        except Exception as e:
            logger.error(f"封面文案生成失败: {str(e)}")
            return title

    def get_workflow_steps(self) -> list:
        """
        获取工作流步骤列表

        Returns:
            list: 工作流步骤
        """
        return [
            {"agent": "topic_agent", "name": "选题生成"},
            {"agent": "outline_agent", "name": "大纲规划"},
            {"agent": "writer_agent", "name": "文章写作"},
            {"agent": "title_agent", "name": "标题优化"},
            {"agent": "review_agent", "name": "内容审核"},
            {"agent": "finalize_agent", "name": "生成最终内容"}
        ]