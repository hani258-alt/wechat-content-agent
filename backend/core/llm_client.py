"""
LLM客户端封装模块
提供统一的LLM调用接口，支持多种模型提供商
"""

import json
import os
import time
from typing import Any, Dict, Optional, List
from openai import OpenAI
from loguru import logger

from backend.config import settings

# #region agent log
def _debug_log(location: str, message: str, data: dict, hypothesis_id: str) -> None:
    try:
        with open("debug-82812b.log", "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "sessionId": "82812b",
                "location": location,
                "message": message,
                "data": data,
                "timestamp": int(time.time() * 1000),
                "hypothesisId": hypothesis_id,
            }, ensure_ascii=False) + "\n")
    except Exception:
        pass
# #endregion


class LLMClient:
    """
    LLM客户端封装类
    提供统一的LLM调用接口
    """

    def __init__(self):
        """
        初始化LLM客户端
        """
        # 移除可能存在的代理环境变量，避免openai库尝试传递proxies参数
        # Docker环境中可能自动设置了HTTP_PROXY/HTTPS_PROXY，导致openai库尝试传递proxies参数
        env_vars_to_unset = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY', 'all_proxy']
        proxy_before = {k: os.environ[k] for k in env_vars_to_unset if k in os.environ}
        for env_var in env_vars_to_unset:
            if env_var in os.environ:
                del os.environ[env_var]
        proxy_after = {k: os.environ[k] for k in env_vars_to_unset if k in os.environ}

        # #region agent log
        import importlib.metadata as _meta
        _debug_log(
            "llm_client.py:__init__",
            "env and package versions before OpenAI init",
            {
                "proxy_before": proxy_before,
                "proxy_after": proxy_after,
                "openai_version": _meta.version("openai"),
                "httpx_version": _meta.version("httpx"),
            },
            "A",
        )
        # #endregion

        # 创建OpenAI客户端配置
        client_kwargs = {
            "api_key": settings.OPENAI_API_KEY,
            "base_url": settings.OPENAI_API_BASE
        }

        # #region agent log
        _debug_log(
            "llm_client.py:__init__",
            "client_kwargs before OpenAI()",
            {"keys": list(client_kwargs.keys())},
            "C",
        )
        # #endregion

        try:
            self.client = OpenAI(**client_kwargs)
            # #region agent log
            _debug_log(
                "llm_client.py:__init__",
                "OpenAI client initialized successfully",
                {},
                "B",
            )
            # #endregion
        except TypeError as e:
            # #region agent log
            _debug_log(
                "llm_client.py:__init__",
                "OpenAI init TypeError",
                {"error": str(e), "httpx_version": _meta.version("httpx")},
                "B",
            )
            # #endregion
            raise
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
        messages = [{"role": "user", "content": prompt}]
        response = self.chat_completion(messages, model, temperature, max_tokens, **kwargs)
        
        try:
            return self._parse_json_response(response["content"])
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {str(e)}")
            logger.error(f"原始响应: {response['content']}")
            raise ValueError(f"LLM返回的内容不是有效的JSON格式")
        except Exception as e:
            logger.error(f"JSON生成失败: {str(e)}")
            raise

    def _parse_json_response(self, content: str) -> Dict[str, Any]:
        """
        从LLM响应中解析第一个完整JSON对象。

        兼容模型在JSON前后添加说明文字、Markdown代码块，或在说明文字中包含示例花括号的情况。
        """
        import re

        decoder = json.JSONDecoder()
        candidates = []

        # 优先解析Markdown代码块中的内容，兼容 ```json / ```JSON / 普通代码块。
        for match in re.finditer(r"```\s*(?:json|JSON)?\s*([\s\S]*?)\s*```", content):
            candidates.append(match.group(1).strip())

        candidates.append(content.strip())

        for candidate in candidates:
            try:
                parsed = json.loads(candidate)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                pass

            for index, char in enumerate(candidate):
                if char != "{":
                    continue
                try:
                    parsed, _ = decoder.raw_decode(candidate[index:])
                except json.JSONDecodeError:
                    continue
                if isinstance(parsed, dict):
                    return parsed

        raise json.JSONDecodeError("No valid JSON object found", content, 0)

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
