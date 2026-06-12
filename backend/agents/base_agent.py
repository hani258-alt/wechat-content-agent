"""
Agent基类
定义Agent的基本接口和公共方法
所有具体Agent继承此类
"""

from typing import Dict, Any, Optional
from loguru import logger

from backend.core import llm_client, format_json, parse_json
from backend.prompts import prompt_manager


class BaseAgent:
    """
    Agent基类
    提供Agent的基本功能和接口
    """

    def __init__(self, agent_name: str):
        """
        初始化Agent

        Args:
            agent_name: Agent名称
        """
        self.agent_name = agent_name
        self.llm_client = llm_client
        self.prompt_manager = prompt_manager
        logger.info(f"Agent {agent_name} 已初始化")

    def get_prompt(self, template_name: str, **kwargs) -> str:
        """
        获取渲染后的提示词

        Args:
            template_name: 模板名称
            **kwargs: 模板变量

        Returns:
            str: 渲染后的提示词
        """
        return self.prompt_manager.render_template(template_name, **kwargs)

    def call_llm(self, prompt: str, format_json: bool = False, **kwargs) -> Any:
        """
        调用LLM

        Args:
            prompt: 提示词
            format_json: 是否返回JSON格式
            **kwargs: 其他参数

        Returns:
            Any: LLM响应
        """
        if format_json:
            return self.llm_client.generate_json(prompt, **kwargs)
        return self.llm_client.generate_text(prompt, **kwargs)

    def log_execution(self, input_data: Dict, output_data: Dict, success: bool = True):
        """
        记录执行日志

        Args:
            input_data: 输入数据
            output_data: 输出数据
            success: 是否成功
        """
        status = "success" if success else "failed"
        logger.info(f"Agent {self.agent_name} 执行{status}")
        logger.debug(f"输入: {format_json(input_data)}")
        logger.debug(f"输出: {format_json(output_data)}")

    def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行Agent的核心逻辑
        子类必须实现此方法

        Args:
            state: 当前工作流状态

        Returns:
            Dict[str, Any]: 更新后的状态
        """
        raise NotImplementedError("子类必须实现run方法")

    def __str__(self) -> str:
        return f"Agent({self.agent_name})"

    def __repr__(self) -> str:
        return self.__str__()