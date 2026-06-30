"""
选题生成Agent
负责根据运营目标生成选题建议
"""

from typing import Dict, Any, List
from loguru import logger

from backend.agents.base_agent import BaseAgent


class TopicAgent(BaseAgent):
    """
    选题生成Agent
    根据用户的运营目标、目标受众和内容风格生成选题建议
    """

    def __init__(self):
        """初始化选题Agent"""
        super().__init__("TopicAgent")

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行选题生成

        Args:
            state: 当前工作流状态

        Returns:
            Dict[str, Any]: 更新后的状态，包含选题列表
            
        Raises:
            ValueError: 当关键输入缺失或LLM调用失败时
        """
        logger.info(f"{self.agent_name} 开始执行")

        # 从状态中获取输入
        user_goal = state.get("user_goal", "")
        target_audience = state.get("target_audience", "")
        content_style = state.get("content_style", "")
        content_channel = state.get("content_channel", "微信公众号")

        if not user_goal:
            error_msg = "缺少用户目标"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # 构建提示词
        prompt = self.get_prompt(
            "topic_generation_basic",
            user_goal=user_goal,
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
        topics = result.get("topics", [])
        
        if not topics:
            error_msg = "LLM返回的选题列表为空"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # 记录执行日志
        self.log_execution(
            input_data={
                "user_goal": user_goal,
                "target_audience": target_audience,
                "content_style": content_style
            },
            output_data={"topics": topics}
        )

        # 更新状态
        state["topics"] = topics
        state["selected_topic"] = topics[0]["title"]
        state["current_agent"] = self.agent_name

        logger.info(f"{self.agent_name} 执行完成，生成了 {len(topics)} 个选题")
        return state

    def generate_topics(
        self,
        user_goal: str,
        target_audience: str = "",
        content_style: str = "",
        template_name: str = "topic_generation_basic"
    ) -> List[Dict[str, Any]]:
        """
        生成选题列表（独立调用方法）

        Args:
            user_goal: 用户运营目标
            target_audience: 目标受众
            content_style: 内容风格
            template_name: 使用的模板名称

        Returns:
            List[Dict[str, Any]]: 选题列表
        """
        prompt = self.get_prompt(
            template_name,
            user_goal=user_goal,
            target_audience=target_audience,
            content_style=content_style
        )

        try:
            result = self.call_llm(prompt, format_json=True)
            return result.get("topics", [])
        except Exception as e:
            logger.error(f"选题生成失败: {str(e)}")
            return []