"""
LLM客户端封装模块
提供统一的LLM调用接口，支持多种模型提供商
"""

import os
from typing import Any, Dict, Optional, List
from openai import OpenAI
from loguru import logger

from backend.config import settings


class LLMClient:
    """
    LLM客户端封装类
    提供统一的LLM调用接口
    """

    def __init__(self):
        """
        初始化LLM客户端
        """
        # 创建OpenAI客户端
        self.client = OpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_API_BASE
        )
        self.model_name = settings.OPENAI_MODEL_NAME
        logger.info(f"LLM客户端已初始化，使用模型: {self.model_name}")

    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 3000,
        **kwargs
    ) -> Dict[str, Any]:
        """
        调用LLM进行对话补全

        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            model: 模型名称，默认为配置的模型
            temperature: 温度参数，控制输出随机性
            max_tokens: 最大token数
            **kwargs: 其他参数

        Returns:
            Dict[str, Any]: 响应结果，包含content和其他信息
        """
        try:
            response = self.client.chat.completions.create(
                model=model or self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )

            # 提取响应内容
            result = {
                "content": response.choices[0].message.content,
                "model": response.model,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                },
                "finish_reason": response.choices[0].finish_reason
            }

            logger.debug(f"LLM调用成功，消耗token: {result['usage']['total_tokens']}")
            return result

        except Exception as e:
            logger.error(f"LLM调用失败: {str(e)}")
            raise

    def generate_text(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 3000,
        **kwargs
    ) -> str:
        """
        生成文本内容

        Args:
            prompt: 提示词
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大token数
            **kwargs: 其他参数

        Returns:
            str: 生成的文本内容
        """
        messages = [{"role": "user", "content": prompt}]
        response = self.chat_completion(messages, model, temperature, max_tokens, **kwargs)
        return response["content"]

    def generate_json(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.5,
        max_tokens: int = 3000,
        **kwargs
    ) -> Dict[str, Any]:
        """
        生成JSON格式的响应

        Args:
            prompt: 提示词
            model: 模型名称
            temperature: 温度参数（建议较低值以保证JSON格式正确）
            max_tokens: 最大token数
            **kwargs: 其他参数

        Returns:
            Dict[str, Any]: 解析后的JSON数据
        """
        import json
        import re

        messages = [{"role": "user", "content": prompt}]
        response = self.chat_completion(messages, model, temperature, max_tokens, **kwargs)
        
        try:
            # 尝试解析JSON
            content = response["content"]
            
            # 尝试用正则表达式提取JSON代码块
            # 处理格式: ```json ... ```
            json_match = re.search(r'```json\s*([\s\S]*?)\s*```', content)
            if json_match:
                content = json_match.group(1)
            else:
                # 如果没有找到代码块标记，尝试提取第一个完整的JSON对象
                # 查找第一个 { 到最后一个 }
                brace_start = content.find('{')
                brace_end = content.rfind('}')
                if brace_start != -1 and brace_end != -1 and brace_start < brace_end:
                    content = content[brace_start:brace_end+1]
            
            return json.loads(content.strip())
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {str(e)}")
            logger.error(f"原始响应: {response['content']}")
            raise ValueError(f"LLM返回的内容不是有效的JSON格式")
        except Exception as e:
            logger.error(f"JSON生成失败: {str(e)}")
            raise

    def get_embedding(
        self,
        text: str,
        model: str = "text-embedding-3-small",
        **kwargs
    ) -> List[float]:
        """
        获取文本的嵌入向量

        Args:
            text: 输入文本
            model: 嵌入模型名称
            **kwargs: 其他参数

        Returns:
            List[float]: 嵌入向量
        """
        try:
            response = self.client.embeddings.create(
                input=text,
                model=model,
                **kwargs
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"嵌入生成失败: {str(e)}")
            raise


# 创建全局LLM客户端实例
llm_client = LLMClient()


def get_llm_client() -> LLMClient:
    """
    获取LLM客户端实例

    Returns:
        LLMClient: LLM客户端实例
    """
    return llm_client