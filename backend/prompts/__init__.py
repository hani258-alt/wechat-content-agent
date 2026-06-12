"""
提示词模板模块
管理所有Agent的提示词模板

导出:
    - prompt_manager: 模板管理器
    - 各Agent的模板模块
"""

# 导出模板管理器
from backend.prompts.prompt_manager import (
    PromptTemplate,
    PromptManager,
    prompt_manager,
    register_templates
)

# 导出各Agent的模板
from backend.prompts import (
    topic_prompts,
    outline_prompts,
    writer_prompts,
    title_prompts,
    review_prompts
)

__all__ = [
    # 模板管理器
    "PromptTemplate",
    "PromptManager",
    "prompt_manager",
    "register_templates",
    
    # 各Agent模板模块
    "topic_prompts",
    "outline_prompts",
    "writer_prompts",
    "title_prompts",
    "review_prompts"
]