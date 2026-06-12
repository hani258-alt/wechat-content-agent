"""
工具函数模块
提供项目中常用的辅助函数
"""

import json
import hashlib
from typing import Any, Dict, Optional
from datetime import datetime


def generate_id(prefix: str = "") -> str:
    """
    生成唯一ID

    Args:
        prefix: ID前缀

    Returns:
        str: 唯一ID
    """
    import uuid
    uid = str(uuid.uuid4()).replace("-", "")
    if prefix:
        return f"{prefix}_{uid}"
    return uid


def format_json(data: Dict[str, Any], indent: int = 2) -> str:
    """
    格式化JSON数据

    Args:
        data: JSON数据
        indent: 缩进空格数

    Returns:
        str: 格式化后的JSON字符串
    """
    return json.dumps(data, indent=indent, ensure_ascii=False)


def parse_json(text: str) -> Optional[Dict[str, Any]]:
    """
    解析JSON字符串

    Args:
        text: JSON字符串

    Returns:
        Optional[Dict[str, Any]]: 解析后的JSON数据，如果解析失败返回None
    """
    try:
        # 移除可能的markdown代码块标记
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        
        return json.loads(text.strip())
    except json.JSONDecodeError:
        return None


def get_current_time() -> datetime:
    """
    获取当前时间

    Returns:
        datetime: 当前时间
    """
    return datetime.now()


def format_time(dt: datetime, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    格式化时间

    Args:
        dt: 时间对象
        fmt: 格式化字符串

    Returns:
        str: 格式化后的时间字符串
    """
    return dt.strftime(fmt)


def calculate_hash(text: str) -> str:
    """
    计算字符串的MD5哈希值

    Args:
        text: 输入字符串

    Returns:
        str: MD5哈希值
    """
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def truncate_text(text: str, max_length: int = 500, suffix: str = "...") -> str:
    """
    截断文本到指定长度

    Args:
        text: 输入文本
        max_length: 最大长度
        suffix: 截断后的后缀

    Returns:
        str: 截断后的文本
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + suffix


def safe_get(dictionary: Dict[str, Any], key: str, default: Any = None) -> Any:
    """
    安全获取字典值

    Args:
        dictionary: 字典
        key: 键
        default: 默认值

    Returns:
        Any: 对应的值或默认值
    """
    if dictionary is None:
        return default
    return dictionary.get(key, default)


def extract_text_after_marker(text: str, marker: str) -> str:
    """
    提取标记后的文本

    Args:
        text: 输入文本
        marker: 标记字符串

    Returns:
        str: 标记后的文本
    """
    index = text.find(marker)
    if index != -1:
        return text[index + len(marker):].strip()
    return text


def count_words(text: str) -> int:
    """
    统计中文字数

    Args:
        text: 输入文本

    Returns:
        int: 字数
    """
    import re
    # 统计中文字符
    chinese_chars = re.findall(r"[\u4e00-\u9fff]", text)
    # 统计英文单词
    english_words = re.findall(r"[a-zA-Z]+", text)
    return len(chinese_chars) + len(english_words)