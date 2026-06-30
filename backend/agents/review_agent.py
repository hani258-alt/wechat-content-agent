"""
内容审核Agent
负责对文章内容进行审核，确保符合规范
"""

from typing import Dict, Any
from loguru import logger

from backend.agents.base_agent import BaseAgent


class ReviewAgent(BaseAgent):
    """
    内容审核Agent
    对文章内容进行合规性和质量审核
    """

    def __init__(self):
        """初始化内容审核Agent"""
        super().__init__("ReviewAgent")

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行内容审核

        Args:
            state: 当前工作流状态

        Returns:
            Dict[str, Any]: 更新后的状态，包含审核结果
            
        Raises:
            ValueError: 当关键输入缺失或LLM调用失败时
        """
        logger.info(f"{self.agent_name} 开始执行")

        # 从状态中获取输入
        title = state.get("optimized_title", "") or state.get("selected_topic", "")
        content = state.get("draft_content", "")

        if not title or not content:
            error_msg = "缺少标题或文章内容"
            logger.error(error_msg)
            raise ValueError(error_msg)

        # 构建提示词
        prompt = self.get_prompt(
            "review_basic",
            title=title,
            content=content,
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
        review_result = result.get("review_result", "不通过")
        quality_score = result.get("quality_score", 0)
        issues = result.get("issues", [])
        summary = result.get("summary", "")

        # 记录执行日志
        self.log_execution(
            input_data={
                "title": title,
                "content_length": len(content)
            },
            output_data={
                "review_result": review_result,
                "quality_score": quality_score,
                "issues_count": len(issues)
            }
        )

        # 更新状态
        state["review_result"] = review_result
        state["quality_score"] = quality_score
        state["review_issues"] = issues
        state["review_summary"] = summary
        state["review_feedback"] = summary if review_result == "不通过" else ""
        state["current_agent"] = self.agent_name

        logger.info(f"{self.agent_name} 执行完成，审核结果: {review_result}")
        return state

    def review_content(
        self,
        title: str,
        content: str,
        target_audience: str = "",
        template_name: str = "review_basic"
    ) -> Dict[str, Any]:
        """
        审核内容（独立调用方法）

        Args:
            title: 文章标题
            content: 文章内容
            target_audience: 目标受众
            template_name: 使用的模板名称

        Returns:
            Dict[str, Any]: 审核结果
        """
        prompt = self.get_prompt(
            template_name,
            title=title,
            content=content,
            target_audience=target_audience
        )

        try:
            return self.call_llm(prompt, format_json=True)
        except Exception as e:
            logger.error(f"内容审核失败: {str(e)}")
            return {"review_result": "不通过", "error": str(e)}