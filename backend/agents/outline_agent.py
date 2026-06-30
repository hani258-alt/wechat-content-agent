"""
大纲规划Agent
负责根据选题生成文章大纲
"""

from typing import Dict, Any
from loguru import logger

from backend.agents.base_agent import BaseAgent


class OutlineAgent(BaseAgent):
    """
    大纲规划Agent
    根据选题和目标受众生成文章大纲
    """

    def __init__(self):
        """初始化大纲Agent"""
        super().__init__("OutlineAgent")

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行大纲规划

        Args:
            state: 当前工作流状态

        Returns:
            Dict[str, Any]: 更新后的状态，包含文章大纲
            
        Raises:
            ValueError: 当关键输入缺失或LLM调用失败时
        """
        logger.info(f"{self.agent_name} 开始执行")

        # 从状态中获取输入
        selected_topic = state.get("selected_topic", "")
        target_audience = state.get("target_audience", "")
        content_style = state.get("content_style", "")
        content_channel = state.get("content_channel", "微信公众号")

        if not selected_topic:
            error_msg = "缺少选题"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # 构建提示词
        prompt = self.get_prompt(
            "outline_generation_basic",
            selected_topic=selected_topic,
            target_audience=target_audience,
            content_style=content_style,
            content_channel=content_channel
        )

        # 调用LLM
        try:
            result = self.call_llm(prompt, format_json=True)
        except Exception as e:
            error_msg = f"LLM调用失败: {str(e)}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # 解析结果
        outline = result
        
        if not outline or not outline.get("sections"):
            error_msg = "LLM返回的大纲为空或格式不正确"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # 记录执行日志
        self.log_execution(
            input_data={
                "selected_topic": selected_topic,
                "target_audience": target_audience,
                "content_style": content_style
            },
            output_data={"outline": outline}
        )

        # 更新状态
        state["outline"] = outline
        state["current_agent"] = self.agent_name

        logger.info(f"{self.agent_name} 执行完成")
        return state

    def generate_outline(
        self,
        selected_topic: str,
        target_audience: str = "",
        content_style: str = "",
        template_name: str = "outline_generation_basic"
    ) -> Dict[str, Any]:
        """
        生成文章大纲（独立调用方法）

        Args:
            selected_topic: 选定的选题
            target_audience: 目标受众
            content_style: 内容风格
            template_name: 使用的模板名称

        Returns:
            Dict[str, Any]: 文章大纲
        """
        prompt = self.get_prompt(
            template_name,
            selected_topic=selected_topic,
            target_audience=target_audience,
            content_style=content_style
        )

        try:
            return self.call_llm(prompt, format_json=True)
        except Exception as e:
            logger.error(f"大纲生成失败: {str(e)}")
            return {}