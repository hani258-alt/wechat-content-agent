"""
核心功能模块
提供LLM客户端、异常处理、工具函数等核心功能

导出:
    - llm_client: LLM客户端
    - utils: 工具函数
"""

# 导出LLM客户端
from backend.core.llm_client import LLMClient, llm_client, get_llm_client

# 导出工具函数
from backend.core.utils import (
    generate_id,
    format_json,
    parse_json,
    get_current_time,
    format_time,
    calculate_hash,
    truncate_text,
    safe_get,
    extract_text_after_marker,
    count_words
)

__all__ = [
    # LLM客户端
    "LLMClient",
    "llm_client",
    "get_llm_client",
    
    # 工具函数
    "generate_id",
    "format_json",
    "parse_json",
    "get_current_time",
    "format_time",
    "calculate_hash",
    "truncate_text",
    "safe_get",
    "extract_text_after_marker",
    "count_words"
]