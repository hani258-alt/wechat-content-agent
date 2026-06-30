"""
文章写作Agent
负责根据大纲生成完整的文章内容
"""

from typing import Dict, Any
from loguru import logger

from backend.agents.base_agent import BaseAgent
from backend.core import format_json


class WriterAgent(BaseAgent):
    """
    文章写作Agent
    根据选题和大纲生成完整的文章内容
    """

    def __init__(self):
        """初始化写作Agent"""
        super().__init__("WriterAgent")

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行文章写作

        Args:
            state: 当前工作流状态

        Returns:
            Dict[str, Any]: 更新后的状态，包含文章内容
            
        Raises:
            ValueError: 当关键输入缺失或LLM调用失败时
        """
        logger.info(f"{self.agent_name} 开始执行")

        # 从状态中获取输入
        selected_topic = state.get("selected_topic", "")
        outline = state.get("outline", {})
        target_audience = state.get("target_audience", "")
        content_style = state.get("content_style", "")
        review_feedback = state.get("review_feedback", "")

        if not selected_topic:
            error_msg = "缺少选题"
            logger.error(error_msg)
            raise ValueError(error_msg)

        if not outline:
            error_msg = "缺少大纲"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # 根据内容风格选择模板
        template_name = self._select_template(content_style)

        # 构建提示词
        prompt = self.get_prompt(
            template_name,
            selected_topic=selected_topic,
            outline=format_json(outline),
            target_audience=target_audience,
            content_style=content_style,
            content_channel=state.get("content_channel", "微信公众号"),
            domain=state.get("domain", ""),
            skill_level=state.get("skill_level", "入门"),
            revision_feedback=review_feedback
        )

        # 调用LLM
        try:
            result = self.call_llm(prompt, format_json=False, max_tokens=4000)
        except Exception as e:
            error_msg = f"LLM调用失败: {str(e)}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # 解析结果（文章内容）
        article_content = result
        
        if not article_content:
            error_msg = "LLM返回的文章内容为空"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # 记录执行日志
        self.log_execution(
            input_data={
                "selected_topic": selected_topic,
                "outline": outline,
                "target_audience": target_audience,
                "content_style": content_style
            },
            output_data={"article_content": article_content[:100] + "..."}
        )

        # 更新状态
        state["draft_content"] = article_content
        state["current_agent"] = self.agent_name

        # 如果是修改，清除审核反馈
        if review_feedback:
            state["review_feedback"] = ""

        logger.info(f"{self.agent_name} 执行完成，文章字数: {len(article_content)}")
        return state

    def _select_template(self, content_style: str) -> str:
        """
        根据内容风格选择模板

        Args:
            content_style: 内容风格

        Returns:
            str: 模板名称
        """
        style_map = {
            "轻松活泼": "writer_casual",
            "专业深度": "writer_professional",
            "故事叙述": "writer_story",
            "干货教程": "writer_tutorial"
        }
        return style_map.get(content_style, "writer_basic")

    def write_article(
        self,
        selected_topic: str,
        outline: Dict[str, Any],
        target_audience: str = "",
        content_style: str = "",
        template_name: str = "writer_basic"
    ) -> str:
        """
        撰写文章（独立调用方法）

        Args:
            selected_topic: 选题
            outline: 大纲
            target_audience: 目标受众
            content_style: 内容风格
            template_name: 使用的模板名称

        Returns:
            str: 文章内容
        """
        prompt = self.get_prompt(
            template_name,
            selected_topic=selected_topic,
            outline=format_json(outline),
            target_audience=target_audience,
            content_style=content_style
        )

        try:
            return self.call_llm(prompt, format_json=False, max_tokens=4000)
        except Exception as e:
            logger.error(f"文章写作失败: {str(e)}")
            return ""