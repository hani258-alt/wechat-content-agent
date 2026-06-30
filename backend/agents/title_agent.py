"""
标题优化Agent
负责优化文章标题，提高点击率
"""

from typing import Dict, Any, List
from loguru import logger

from backend.agents.base_agent import BaseAgent


class TitleAgent(BaseAgent):
    """
    标题优化Agent
    根据文章内容生成多个优化标题
    """

    def __init__(self):
        """初始化标题优化Agent"""
        super().__init__("TitleAgent")

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行标题优化

        Args:
            state: 当前工作流状态

        Returns:
            Dict[str, Any]: 更新后的状态，包含优化标题
            
        Raises:
            ValueError: 当关键输入缺失或LLM调用失败时
        """
        logger.info(f"{self.agent_name} 开始执行")

        # 从状态中获取输入
        selected_topic = state.get("selected_topic", "")
        draft_content = state.get("draft_content", "")

        if not selected_topic and not draft_content:
            error_msg = "缺少标题或文章内容"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # 构建内容摘要
        content_summary = draft_content[:500] if draft_content else selected_topic

        # 构建提示词
        prompt = self.get_prompt(
            "title_optimization_basic",
            original_title=selected_topic,
            content_summary=content_summary,
            target_audience=state.get("target_audience", ""),
            content_channel=state.get("content_channel", "微信公众号")
        )

        # 调用LLM
        try:
            result = self.call_llm(prompt, format_json=True)
        except Exception as e:
            error_msg = f"LLM调用失败: {str(e)}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # 解析结果
        optimized_titles = result.get("optimized_titles", [])
        
        if not optimized_titles:
            error_msg = "LLM返回的标题列表为空"
            logger.error(error_msg)
            raise ValueError(error_msg)
            
        best_title = optimized_titles[0]["title"]

        # 记录执行日志
        self.log_execution(
            input_data={
                "original_title": selected_topic,
                "content_summary": content_summary[:100] + "..."
            },
            output_data={"optimized_titles": optimized_titles}
        )

        # 更新状态
        state["optimized_title"] = best_title
        state["title_options"] = optimized_titles
        state["current_agent"] = self.agent_name

        logger.info(f"{self.agent_name} 执行完成，生成了 {len(optimized_titles)} 个标题")
        return state

    def optimize_title(
        self,
        original_title: str,
        content_summary: str = "",
        target_audience: str = "",
        template_name: str = "title_optimization_basic"
    ) -> List[Dict[str, Any]]:
        """
        优化标题（独立调用方法）

        Args:
            original_title: 原始标题
            content_summary: 内容摘要
            target_audience: 目标受众
            template_name: 使用的模板名称

        Returns:
            List[Dict[str, Any]]: 优化后的标题列表
        """
        prompt = self.get_prompt(
            template_name,
            original_title=original_title,
            content_summary=content_summary,
            target_audience=target_audience
        )

        try:
            result = self.call_llm(prompt, format_json=True)
            return result.get("optimized_titles", [])
        except Exception as e:
            logger.error(f"标题优化失败: {str(e)}")
            return []